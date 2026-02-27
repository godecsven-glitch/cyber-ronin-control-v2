"""Claude API wrapper for agent LLM transport."""

import time
from typing import Optional

import anthropic
from anthropic import APIError, APITimeoutError

from core.config import get_config
from core.exceptions import LLMTransportError


class LLMClient:
    """Clean transport layer for Claude API."""

    def __init__(
        self,
        model: str = "claude-sonnet-4-20250514",
        temperature: float = 0.3,
        max_tokens: int = 4000,
        timeout: float = 60.0,
        max_retries: int = 3,
    ):
        config = get_config()
        api_key = config.anthropic_api_key
        if not api_key:
            raise LLMTransportError("ANTHROPIC_API_KEY not configured")

        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.max_retries = max_retries

    def generate(self, prompt: str) -> str:
        """
        Generate completion from Claude API.

        Retries on transient failures.
        Raises LLMTransportError on persistent failure.
        """
        last_error: Optional[Exception] = None

        for attempt in range(self.max_retries):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    timeout=self.timeout,
                    messages=[{"role": "user", "content": prompt}],
                )

                if not response.content:
                    raise LLMTransportError("Empty response from Claude API")

                return response.content[0].text

            except APITimeoutError as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                continue

            except APIError as e:
                status_code = getattr(e, "status_code", None)

                if status_code and status_code >= 500 and attempt < self.max_retries - 1:
                    last_error = e
                    time.sleep(2 ** attempt)
                    continue

                raise LLMTransportError(
                    f"Claude API error: {str(e)}",
                    status_code=status_code,
                    retry_count=attempt + 1,
                ) from e

            except Exception as e:
                raise LLMTransportError(
                    f"Unexpected error during LLM call: {str(e)}",
                    retry_count=attempt + 1,
                ) from e

        raise LLMTransportError(
            f"Max retries ({self.max_retries}) exceeded",
            retry_count=self.max_retries,
        ) from last_error
