"""
GPT-6-Astra Azure Agent configuration and client wrapper.

Provides a GPT6AgentAzureClientWrapper that calls a published Azure AI Foundry
agent endpoint (OpenAI Responses protocol) directly, e.g.:
    https://<resource>.services.ai.azure.com/api/projects/<project>/agents/<agent>/endpoint/protocols/openai

Uses DefaultAzureCredential (e.g. `az login`) for Entra authentication.

The model and reasoning effort are fixed by the agent definition in Foundry;
the endpoint rejects per-request `reasoning`. Passing `reasoning_effort` instead
calls the agent's model deployment directly through the project's OpenAI
endpoint at that effort (e.g. "xhigh"), with the web_search tool unless
`web_search=False`.

The same wrapper also serves the GPT-5.4 and GPT-4.1 Foundry backends; see
get_high_reasoning_client() in config/azure_config.py.

Requirements:
    pip install openai azure-identity
"""
import os
import asyncio
import functools
import logging
from typing import List, Optional, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv("config.env")

logger = logging.getLogger(__name__)


class GPT6AgentAzureClientWrapper:
    """
    Wrapper for the GPT-6-Astra Azure agent endpoint that mimics the
    high-reasoning client interface.
    """

    DEFAULT_TIMEOUT_SECONDS = 600  # 10 minutes
    TOKEN_SCOPE = "https://ai.azure.com/.default"

    def __init__(self, timeout_seconds: int = None, reasoning_effort: str = None,
                 endpoint: str = None, model: str = None, web_search: bool = True,
                 direct: bool = None):
        """Initialize the agent endpoint client.

        Args:
            timeout_seconds: Timeout for API calls in seconds (default: 600 = 10 minutes)
            reasoning_effort: If set, bypass the agent and call its model deployment
                directly with this reasoning effort.
            endpoint: Agent endpoint URL (default: AZURE_GPT6_AGENT_ENDPOINT)
            model: Deployment name for direct calls (default: AZURE_GPT6_MODEL / gpt-6-astra)
            web_search: Attach the web_search tool on direct deployment calls.
            direct: Call the deployment directly (default: True iff reasoning_effort is set).
        """
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        from openai import OpenAI

        self.endpoint = (endpoint or os.getenv("AZURE_GPT6_AGENT_ENDPOINT", "")).rstrip("/")
        api_version = os.getenv("AZURE_GPT6_AGENT_API_VERSION", "2025-11-15-preview")

        if not self.endpoint:
            raise ValueError(
                "Missing GPT-6 Azure Agent environment variables. Please check config.env contains:\n"
                "- AZURE_GPT6_AGENT_ENDPOINT (…/agents/<agent>/endpoint/protocols/openai)\n"
                "- AZURE_GPT6_AGENT_API_VERSION (optional, defaults to '2025-11-15-preview')"
            )
        # Accept the full .../responses URL as well as the base URL.
        if self.endpoint.endswith("/responses"):
            self.endpoint = self.endpoint[: -len("/responses")]

        self.timeout = timeout_seconds or self.DEFAULT_TIMEOUT_SECONDS
        self.reasoning_effort = reasoning_effort
        self.model = model or os.getenv("AZURE_GPT6_MODEL", "gpt-6-astra")
        self.web_search = web_search
        self.direct = bool(reasoning_effort) if direct is None else direct
        self._token_provider = get_bearer_token_provider(
            DefaultAzureCredential(), self.TOKEN_SCOPE
        )

        if self.direct:
            # Project-level endpoint: .../api/projects/<project>/openai
            base_url = self.endpoint.split("/agents/")[0] + "/openai"
        else:
            base_url = self.endpoint

        self.client = OpenAI(
            base_url=base_url,
            api_key="unused",  # replaced per call with a fresh Entra token
            default_query={"api-version": api_version},
            timeout=self.timeout,
            # No SDK-internal retries: they would reuse this call's (possibly expired)
            # token. The workflow's retry loop re-enters _call_api with a fresh one.
            max_retries=0,
        )

        logger.info(
            f"GPT6AgentAzureClientWrapper: Initialized with base_url={base_url}, "
            f"model={self.model if self.direct else 'agent'}, "
            f"reasoning_effort={self.reasoning_effort or 'default'}, web_search={self.web_search}"
        )

    def _messages_to_input(self, messages: List[Any]) -> str:
        """
        Convert AutoGen message objects to a single input string for the responses API.

        Args:
            messages: List of SystemMessage/UserMessage objects

        Returns:
            str: Combined input string
        """
        parts = []
        for msg in messages:
            if hasattr(msg, 'content'):
                content = msg.content
                msg_type = type(msg).__name__
                if 'System' in msg_type:
                    parts.append(f"[SYSTEM INSTRUCTIONS]\n{content}")
                else:
                    parts.append(f"[USER REQUEST]\n{content}")
        return "\n\n".join(parts)

    def _clean_json_response(self, text: str) -> str:
        """Strip markdown code fences from JSON responses."""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()

    def _call_api(self, input_text: str):
        """Synchronous API call for use with run_in_executor."""
        logger.info(
            f"GPT6AgentAzureClientWrapper: Starting API call (timeout={self.timeout}s)..."
        )

        try:
            client = self.client.with_options(api_key=self._token_provider())
            kwargs = {}
            if self.direct:
                kwargs["model"] = self.model
                if self.reasoning_effort:
                    kwargs["reasoning"] = {"effort": self.reasoning_effort}
                if self.web_search:
                    kwargs["tools"] = [{"type": "web_search"}]
            result = client.responses.create(
                input=[{"role": "user", "content": input_text}],
                **kwargs,
            )
            logger.info(
                f"GPT6AgentAzureClientWrapper: API call completed "
                f"(model={getattr(result, 'model', '?')}, usage={getattr(result, 'usage', None)})"
            )
            return result
        except Exception as e:
            logger.error(
                f"GPT6AgentAzureClientWrapper: API call failed: "
                f"{type(e).__name__}: {str(e)}"
            )
            raise

    async def create(
        self,
        messages: List[Any],
        json_output: bool = False,
        extra_create_args: Optional[dict] = None
    ):
        """
        Create a completion using the GPT-6-Astra agent via the responses API.

        Interface matches the high-reasoning client create() exactly.

        Args:
            messages: List of SystemMessage/UserMessage objects
            json_output: Whether to request JSON output
            extra_create_args: Additional arguments (accepted for interface compat, ignored)

        Returns:
            GPT5Response: Response with .content and .reasoning attributes
        """
        from config.azure_config import GPT5Response

        input_text = self._messages_to_input(messages)

        if json_output:
            input_text += (
                "\n\n[OUTPUT FORMAT]\n"
                "You must respond with valid JSON only. "
                "No markdown, no explanation, just the JSON object."
            )

        logger.info(
            "GPT6AgentAzureClientWrapper.create: Awaiting agent API call "
            "(this may take several minutes)..."
        )

        try:
            loop = asyncio.get_running_loop()
            result = await loop.run_in_executor(
                None,
                functools.partial(self._call_api, input_text)
            )

            output_text = result.output_text if hasattr(result, 'output_text') else str(result)

            if json_output:
                output_text = self._clean_json_response(output_text)

            logger.info(
                f"GPT6AgentAzureClientWrapper.create: Response received "
                f"({len(output_text)} chars)"
            )

            logger.info("Rate limit delay: waiting 10 seconds...")
            await asyncio.sleep(10)

            return GPT5Response(content=output_text)

        except Exception as e:
            logger.error(
                f"GPT6AgentAzureClientWrapper.create: Failed with "
                f"{type(e).__name__}: {str(e)}"
            )
            raise
