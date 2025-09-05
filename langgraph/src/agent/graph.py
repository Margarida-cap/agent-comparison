
from __future__ import annotations

from dataclasses import dataclass
# from typing import Any, Dict, TypedDict

from langgraph.graph import StateGraph
from langgraph.runtime import Runtime
from dotenv import load_dotenv

# import json
import os
from agent.tools import validate_id, validate_address, sanctions_lookup
from agent.context import Context
from agent.state import OnboardingState

# from langchain.chat_models import init_chat_model
from langchain_openai import AzureChatOpenAI
# from langgraph.checkpoint.memory import InMemorySaver
from langsmith.wrappers import wrap_openai
from langsmith import traceable



from pydantic import BaseModel, Field
from typing_extensions import Literal





async def kyc_node(state: OnboardingState):
    id_ok = await validate_id(state.customer)
    address_ok = await validate_address(state.customer)
    kyc_passed = id_ok and address_ok
    return {"kyc_passed": kyc_passed}


async def sanctions_node(state: OnboardingState):
    sanctions_hit = await sanctions_lookup(state.customer)
    return {"sanctions_hit": sanctions_hit}
    # return state


llm = AzureChatOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"],
    openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"],
)

class RiskAssessmentResponse(BaseModel):
    risk_level: Literal["high", "medium", "low"] = Field(
        description="Based on the customer's profile, assess their risk level.",
    )
    reasoning: str = Field(
        description="Explain the reasoning behind the risk level assessment.",
    )

risk_llm = llm.with_structured_output(RiskAssessmentResponse)

async def risk_agent(state: OnboardingState,  runtime: Runtime[Context]):
    sys_prompt = runtime.context.system_prompt_risk_agent.format(
        customer=state.customer,
        kyc_passed=state.kyc_passed,
        sanctions_hit=state.sanctions_hit
    )
    resp : RiskAssessmentResponse = await risk_llm.ainvoke([{"role": "system", "content": sys_prompt}])
    
    # state.risk_level = resp.risk_level
    # state.reasoning = resp.reasoning
    # return state
    return {"risk_level": resp.risk_level, "reasoning": resp.reasoning}





class DecisionResponse(BaseModel):
    decision: Literal["approved", "rejected", "escalate"] = Field(
        description="Decide if the is a customer fulfils the criteria for onboarding.",
    )
    reasoning: str = Field(
        description="If the customer is rejected or excalated, explain why they were not approved.",
    )

decision_llm = llm.with_structured_output(DecisionResponse)

async def decision_agent(state: OnboardingState,  runtime: Runtime[Context]):
    sys_prompt = runtime.context.system_prompt_decision_agent.format(
        customer=state.customer,
        kyc_passed=state.kyc_passed,
        sanctions_hit=state.sanctions_hit,
        risk_level= state.risk_level
    )
    resp : DecisionResponse = await decision_llm.ainvoke([{"role": "system", "content": sys_prompt}])
    print(resp)

    # state.decision = resp.decision 
    # state.reasoning = resp.reasoning
    return {"decision": resp.decision, "reasoning": resp.reasoning}



# -----------------
# Graph Definition
# -----------------
workflow = StateGraph(OnboardingState, context_schema=Context)

workflow.add_node("kyc", kyc_node)
workflow.add_node("sanctions", sanctions_node)
workflow.add_node("risk", risk_agent)
workflow.add_node("decision", decision_agent)

# Define edges
workflow.set_entry_point("kyc")
workflow.add_edge("kyc", "sanctions")
workflow.add_edge("sanctions", "risk")
workflow.add_edge("risk", "decision")
workflow.add_edge("decision", "__end__")

# Compile graph
graph = workflow.compile(name="KYC Decision Workflow")
