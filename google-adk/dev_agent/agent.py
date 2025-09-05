from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

import os

deployment = os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"]

root_agent = Agent(
    model=LiteLlm(model=f"azure/{deployment}"), 
    name="dev_agent",
    instruction="You are a helpful assistant.",
)

