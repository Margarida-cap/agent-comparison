"""Define the configurable parameters for the agent."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, fields
from typing import Annotated

from agent import prompts



@dataclass(kw_only=True)
class Context:
    """The context for the agent."""

    system_prompt_risk_agent: str = field(
        default=prompts.SYSTEM_PROMPT_RISK_AGENT,
        metadata={
            "description": "The system prompt to use for the risk agent's interactions. "
            "This prompt sets the context and behavior for the risk assessment."
        },
    )

    system_prompt_decision_agent: str = field(
        default=prompts.SYSTEM_PROMPT_DECISION_AGENT,
        metadata={
            "description": "The system prompt to use for the decision agent's interactions. "
            "This prompt sets the context and behavior for the onboarding decision."
        },
    )

    # model: Annotated[str, {"__template_metadata__": {"kind": "llm"}}] = field(
    #     default="anthropic/claude-3-5-sonnet-20240620",
    #     metadata={
    #         "description": "The name of the language model to use for the agent's main interactions. "
    #         "Should be in the form: provider/model-name."
    #     },
    # )

    # def __post_init__(self) -> None:
    #     """Fetch env vars for attributes that were not passed as args."""
    #     for f in fields(self):
    #         if not f.init:
    #             continue

    #         if getattr(self, f.name) == f.default:
    #             setattr(self, f.name, os.environ.get(f.name.upper(), f.default))
