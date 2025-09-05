import logging
import os
from pydantic import BaseModel, Field
from typing_extensions import Literal

# from strands import tool
from strands import Agent
from strands_tools import workflow
from model import AzureOpenAIModel

from dotenv import load_dotenv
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


# @tool
# def risk_assessment_tool(customer, kyc_passed, sanctions_hit):
#     # Dummy risk scoring
#     risk_score = 0
#     if customer.get("income", 0) < 20000:
#         risk_score += 1
#     if customer.get("pep_flag", False):
#         risk_score += 2
#     if sanctions_hit:
#         risk_score += 2
#     if not kyc_passed:
#         risk_score += 2
#     if risk_score >= 2:
#         return "high"
#     elif risk_score == 1:
#         return "medium"
#     else:
#         return "low"

# @tool
# def decision_tool(kyc_passed, sanctions_hit, risk_level):
#     if not kyc_passed:
#         return "rejected"
#     elif sanctions_hit:
#         return "escalate"
#     elif risk_level == "high":
#         return "escalate"
#     else:
#         return "approved"

class RiskAssessmentResponse(BaseModel):
    risk_level: Literal["high", "medium", "low"] = Field(
        description="Based on the customer's profile, assess their risk level.",
    )
    reasoning: str = Field(
        description="Explain the reasoning behind the risk level assessment.",
    )
class DecisionResponse(BaseModel):
    decision: Literal["approved", "rejected", "escalate"] = Field(
        description="Decide if the is a customer fulfils the criteria for onboarding.",
    )
    reasoning: str = Field(
        description="If the customer is rejected or excalated, explain why they were not approved.",
    )

class OnboardingWorkflow:
    def __init__(self):
        # Setup logger
        self.logger = logging.getLogger("OnboardingWorkflow")
        logging.basicConfig(level=logging.INFO)

        api_key = os.environ["AZURE_OPENAI_API_KEY"]
        azure_endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
        api_version = os.environ["AZURE_OPENAI_API_VERSION"]
        deployment = os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"]

        # Create model instance
        # TODO: Can be subsituted by LiteLLM implementation
        self.model = AzureOpenAIModel(
            client_args={
                "api_key" : api_key,
                "azure_endpoint" : azure_endpoint,
                "api_version" : api_version,
            },
            model_id=deployment,    
            params={"max_completion_tokens": 1500},
        )

        self.risk_agent = Agent(
            model=self.model, 
            name="risk_agent",
            system_prompt="""
                You are a banking risk officer. 
                Customer profile: {customer}
                KYC passed: {kyc_passed}
                Sanctions hit: {sanctions_hit}
                
                Assess the customer's risk level as "Low", "Medium", or "High".
                Give a short explanation.
                Return output in JSON with fields: risk_level, reasoning.
            """,
            # tools=[risk_assessment_tool]
        )
        self.decision_agent = Agent(
            model=self.model,  
            name="decision_agent",
            system_prompt="""
                You are a compliance officer deciding customer onboarding.
                Customer profile: {customer}
                KYC passed: {kyc_passed}
                Sanctions hit: {sanctions_hit}
                Risk level: {risk_level}
                
                Decide if the customer should be "Approved", "Escalated", or "Rejected".
                - Reject if sanctions hit is True.
                - Escalate if information is unclear or medium risk.
                - Approve only if everything is clear and risk is low.
                
                Provide a JSON response: 
                {{ "decision": "...", "reasoning": "..." }}
            """,
            # tools=[decision_tool]
        )


    def execute(self, customer):
        # KYC
        id_ok = validate_id_tool(customer)
        addr_ok = validate_address_tool(customer)
        kyc_passed = id_ok and addr_ok
        self.logger.info(f"KYC step: id_ok={id_ok}, addr_ok={addr_ok}, kyc_passed={kyc_passed}")

        # Sanctions
        sanctions_hit = sanctions_lookup_tool(customer)
        self.logger.info(f"Sanctions step: sanctions_hit={sanctions_hit}")

        # Risk (LLM agent with structured output)
        risk_response : RiskAssessmentResponse = self.risk_agent.structured_output(
            RiskAssessmentResponse,
            f"Assess the risk for the following customer: {customer}. KYC passed: {kyc_passed}. Sanctions hit: {sanctions_hit}."
        )
        self.logger.info(f"Risk step: risk_response_text={risk_response}\n")

        # Decision (LLM agent with structured output)
        decision_response : DecisionResponse = self.decision_agent.structured_output(
            DecisionResponse,
            f"Decide if you should accept a customer with the following characteristics: KYC passed: {kyc_passed}. Sanctions hit: {sanctions_hit}. Risk level: {risk_response.risk_level}.",
        )
        
        self.logger.info(f"Decision step: decision={decision_response}")

        return {
            "kyc_passed": kyc_passed,
            "sanctions_hit": sanctions_hit,
            "risk_level": risk_response.risk_level,
            "risk_reasoning": risk_response.reasoning,
            "decision": decision_response.decision,
            "decision_reasoning": decision_response.reasoning
        }
    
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
    result = workflow.execute(customer)