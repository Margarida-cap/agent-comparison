"""Adapated from OpenAI model provider.

- Docs: https://platform.openai.com/docs/overview
"""

import logging
from typing import Any, Optional
from typing_extensions import Unpack

import openai
from strands.models.openai import OpenAIModel

logger = logging.getLogger(__name__)


class AzureOpenAIModel(OpenAIModel):

    def __init__(self, client_args: Optional[dict[str, Any]] = None, **model_config: Unpack[OpenAIModel.OpenAIConfig]) -> None:
        """Initialize provider instance.

        Args:
            client_args: Arguments for the OpenAI client.
                For a complete list of supported arguments, see https://pypi.org/project/openai/.
            **model_config: Configuration options for the OpenAI model.
        """
        self.config = dict(model_config)

        logger.debug("config=<%s> | initializing", self.config)

        client_args = client_args or {}
        self.client = openai.AsyncAzureOpenAI(**client_args)
