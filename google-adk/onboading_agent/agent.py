import os
import logging
import asyncio
import json
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing_extensions import Literal


from google.adk import Agent
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google.adk.events import Event, EventActions
import time

load_dotenv()



def validate_id_tool(customer):
    # Dummy implementation; replace with real logic
    return customer.get("id_number") and len(customer["id_number"]) == 10

def validate_address_tool(customer):
    # Dummy implementation; replace with real logic
    return bool(customer.get("address"))

def sanctions_lookup_tool(customer):
    # Dummy implementation; replace with real logic
    return customer.get("name") == "Alice Smith" and customer.get("nationality") == "US"


# --- Structured output models ---
class RiskAssessmentResponse(BaseModel):
    risk_level: Literal["high", "medium", "low"] = Field(
        description="Based on the customer's profile, assess their risk level.",
    )
    reasoning: str = Field(
        description="Explain the reasoning behind the risk level assessment.",
    )

class DecisionResponse(BaseModel):
    decision: Literal["approved", "rejected", "escalate"] = Field(
        description="Decide if the customer fulfills the criteria for onboarding.",
    )
    reasoning: str = Field(
        description="If the customer is rejected or escalated, explain why they were not approved.",
    )


APP_NAME = "agent_comparison_app"
USER_ID = "test_user_456"
SESSION_ID = "session_xyz"


class OnboardingWorkflow:
    def __init__(self):
        self.logger = logging.getLogger("OnboardingWorkflow")
        logging.basicConfig(level=logging.INFO)

        deployment = os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"]


        self.risk_agent = Agent( #LlmAgent
            model=LiteLlm(model=f"azure/{deployment}"),
            name="risk_agent",
            instruction="""
                You are a banking risk officer. 
                Customer profile: {customer}
                KYC passed: {kyc_passed}
                Sanctions hit: {sanctions_hit}
                
                Assess the customer's risk level as "Low", "Medium", or "High".
                Give a short explanation.
                Return output in JSON with fields: risk_level, reasoning.
            """,
            output_schema=RiskAssessmentResponse,
            output_key="risk_assessment"
        )
        self.decision_agent = Agent(
            model=LiteLlm(model=f"azure/{deployment}"),
            name="decision_agent",
            instruction="""
                You are a compliance officer deciding customer onboarding.
                Customer profile: {customer}
                KYC passed: {kyc_passed}
                Sanctions hit: {sanctions_hit}
                Risk level: {risk_level}
                
                Decide if the customer should be "Approved", "Escalated", or "Rejected".
                - Reject if sanctions hit is True.
                - Escalate if information is unclear or medium risk.
                - Approve only if everything is clear and risk is low.
                
                Return output in JSON with fields: decision, reasoning.
            """,
            output_schema=DecisionResponse,
            output_key="onboarding_decision"
        )

        # Set up Session Management and Runners ---
        self.session_service = InMemorySessionService()

        self.risk_agent_runner = Runner(
            agent=self.risk_agent,
            app_name=APP_NAME,
            session_service=self.session_service
        )
        self.decision_agent_runner = Runner(
            agent=self.decision_agent,
            app_name=APP_NAME,
            session_service=self.session_service
        )

    # TODO: try passing session variable instead of session_id
    async def _call_agent_and_print(self,
        runner_instance: Runner,
        agent_instance: LlmAgent,
        session_id: str,
        query_json: str
    ):
        """Sends a query to the specified agent/runner and prints results."""
        print(f"\n>>> Calling Agent: '{agent_instance.name}' | Query: {query_json}")

        user_content = types.Content(role='user', parts=[types.Part(text=query_json)])

        final_response_content = "No final response received."
        async for event in runner_instance.run_async(user_id=USER_ID, session_id=session_id, new_message=user_content):
            # print(f"Event: {event.type}, Author: {event.author}") # Uncomment for detailed logging
            if event.is_final_response() and event.content and event.content.parts:
                # For output_schema, the content is the JSON string itself
                final_response_content = event.content.parts[0].text

        print(f"<<< Agent '{agent_instance.name}' Response: {final_response_content}")

        current_session = await self.session_service.get_session(app_name=APP_NAME,
                                                    user_id=USER_ID,
                                                    session_id=session_id)
        stored_output = current_session.state.get(agent_instance.output_key)

        # Pretty print if the stored output looks like JSON (likely from output_schema)
        print(f"--- Session State ['{agent_instance.output_key}']: ", end="")
        try:
            # Attempt to parse and pretty print if it's JSON
            parsed_output = json.loads(stored_output)
            print(json.dumps(parsed_output, indent=2))
            return parsed_output
        except (json.JSONDecodeError, TypeError):
            # Otherwise, probably if already json, print as string
            print(stored_output)
            print("-" * 30)
            return stored_output


    async def main(self, customer):
           
        # KYC
        id_ok = validate_id_tool(customer)
        addr_ok = validate_address_tool(customer)
        kyc_passed = id_ok and addr_ok
        self.logger.info(f"KYC step: id_ok={id_ok}, addr_ok={addr_ok}, kyc_passed={kyc_passed}")

        # Sanctions
        sanctions_hit = sanctions_lookup_tool(customer)
        self.logger.info(f"Sanctions step: sanctions_hit={sanctions_hit}")

        # Initial session state
        state = {
            "kyc_passed": kyc_passed,
            "sanctions_hit": sanctions_hit,
            "customer": customer
        }
        
        print("--- Creating Session ---")
        session = await self.session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID, state=state)

        print("--- Agent workflow ---")
        risk_response = await self._call_agent_and_print(self.risk_agent_runner, self.risk_agent, SESSION_ID, f"Assess the risk for the customer.")

        # Update session state with risk assessment for the decision agent to use
        actions_with_update = EventActions(state_delta=risk_response)
        system_event = Event(
            invocation_id="update_risk_assessment",
            author="system", # Or 'agent', 'tool' etc.
            actions=actions_with_update,
            timestamp=time.time()
        )
        # --- Append the Event (This updates the state) ---
        await self.session_service.append_event(session, system_event)

        decision = await self._call_agent_and_print(self.decision_agent_runner, self.decision_agent, SESSION_ID, f"Decide if you should accept a customer with the previously derived characteristics.")
        return decision

        





if __name__ == "__main__":

    customer = {
        "customer_id": "C001",
        "name": "Alice Smith",
        "dob": "1990-05-12",
        "id_number": "1234567890",
        "address": "123 Main Street",
        "nationality": "US",
        "occupation": "Engineer",
        "income": 55000,
        "pep_flag": False
    }
    workflow = OnboardingWorkflow()
    asyncio.run(workflow.main(customer))
    