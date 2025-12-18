"""Ollama API client for commit message generation."""

import httpx


class OllamaClient:
    """Client for interacting with Ollama API to generate commit messages.

    Attributes:
        endpoint: Base URL of the Ollama API endpoint
        timeout: Request timeout in seconds
    """

    def __init__(self, endpoint: str, timeout: int):
        """Initialize Ollama client.

        Args:
            endpoint: Base URL of Ollama API (e.g., "http://ollama.ikaganacar.com")
            timeout: Request timeout in seconds
        """
        self.endpoint = endpoint.rstrip("/")
        self.timeout = httpx.Timeout(timeout)

    def generate_message(self, diff: str, system_prompt: str, model: str) -> str:
        """Generate commit message from git diff using Ollama LLM.

        Args:
            diff: Git diff content to analyze
            system_prompt: System prompt instructing message format
            model: LLM model name (e.g., "codellama:7b")

        Returns:
            Generated commit message text

        Raises:
            httpx.TimeoutException: Request exceeded configured timeout
            httpx.ConnectError: Failed to connect to Ollama endpoint
            httpx.HTTPStatusError: HTTP error response (404, 500, etc.)
            ValueError: Malformed response or missing 'response' field
        """
        url = f"{self.endpoint}/api/generate"
        payload = {
            "model": model,
            "prompt": diff,
            "system": system_prompt,
            "stream": False,
            "options": {"temperature": 0.7, "top_p": 0.9},
        }

        with httpx.Client(timeout=self.timeout) as client:
            try:
                response = client.post(url, json=payload)
                response.raise_for_status()  # Raises HTTPStatusError for 4xx/5xx

                data = response.json()
                if "response" not in data:
                    raise ValueError(
                        "Missing 'response' field in Ollama API response"
                    )

                return data["response"]

            except httpx.TimeoutException:
                # Re-raise timeout exceptions as-is
                raise
            except httpx.ConnectError:
                # Re-raise connection errors as-is
                raise
            except httpx.HTTPStatusError:
                # Re-raise HTTP errors as-is
                raise
