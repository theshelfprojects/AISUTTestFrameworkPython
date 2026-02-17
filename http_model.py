"""HTTP-backed AI model adapter.

Implements AIModel by making HTTP requests to a configurable endpoint.

Usage examples:

from http_model import HTTPAIModel
m = HTTPAIModel("https://api.example.com/generate", method="POST", payload_key="prompt", response_key="text", headers={"Authorization":"Bearer ..."})
resp = m.generate("Hello")

Behavior:
- If method is POST, the adapter sends JSON {payload_key: prompt}.
- If method is GET, it sends the prompt as a query param named payload_key.
- It attempts to parse JSON responses and extract common fields like `text`, `output`,
  `result`, `response`, or `generated_text`. If none of these exist it returns
  the whole JSON as a string. If response is not JSON, it returns raw text.
- Network/HTTP errors are re-raised as RuntimeError with a helpful message.
"""
from typing import Optional, Mapping, Any, Dict, Tuple

from .ai_model import AIModel


class HTTPAIModel(AIModel):
    def __init__(
        self,
        url: str,
        method: str = "POST",
        headers: Optional[Mapping[str, str]] = None,
        payload_key: str = "prompt",
        response_key: Optional[str] = None,
        timeout: Optional[float] = None,
        bearer_token: Optional[str] = None,
        basic_auth: Optional[Tuple[str, str]] = None,
    ) -> None:
        """Create an HTTP-backed AI model adapter.

        Args:
            url: endpoint URL to call.
            method: "POST" or "GET" (case-insensitive).
            headers: optional headers to add to the request.
            payload_key: JSON key (POST) or query param name (GET) used for the prompt.
            response_key: when set, extract this key from JSON responses.
            timeout: default timeout in seconds for requests (can be overridden per-call).
            bearer_token: optional bearer token to add as Authorization header.
            basic_auth: optional (username, password) tuple for HTTP basic auth.
        """
        self.url = url
        self.method = method.upper()
        self.headers = dict(headers) if headers else {}
        self.payload_key = payload_key
        self.response_key = response_key
        self.timeout = timeout
        self.bearer_token = bearer_token
        self.basic_auth = basic_auth

        # Inject bearer token into headers if provided
        if self.bearer_token:
            self.headers.setdefault("Authorization", f"Bearer {self.bearer_token}")

    def generate(self, prompt: str, timeout: Optional[float] = None) -> str:
        """Send the prompt to the configured HTTP endpoint and return the textual result."""
        try:
            import requests
        except Exception as e:  # pragma: no cover - dependency issue
            raise RuntimeError("requests library is required for HTTPAIModel: " + str(e))

        t = timeout if timeout is not None else self.timeout

        auth = None
        if self.basic_auth:
            # requests will accept an (user, pass) tuple
            auth = self.basic_auth

        try:
            if self.method == "POST":
                payload: Dict[str, Any] = {self.payload_key: prompt}
                resp = requests.post(self.url, json=payload, headers=self.headers, timeout=t, auth=auth)
            else:
                params = {self.payload_key: prompt}
                resp = requests.get(self.url, params=params, headers=self.headers, timeout=t, auth=auth)

            resp.raise_for_status()

            # Try parsing JSON first
            try:
                j = resp.json()
            except ValueError:
                # Not JSON, return text
                return resp.text or ""

            # If specific response_key requested and present, return it
            if self.response_key is not None and self.response_key in j:
                return str(j[self.response_key])

            # Common response keys used by text-generation APIs
            for k in ("text", "output", "result", "response", "generated_text"):
                if isinstance(j, Mapping) and k in j:
                    return str(j[k])

            # If it's a mapping with a single value, return that
            if isinstance(j, Mapping) and len(j) == 1:
                return str(next(iter(j.values())))

            # Otherwise return the JSON string representation
            import json

            return json.dumps(j)

        except requests.exceptions.RequestException as exc:
            # Wrap requests exceptions to keep interface simple for tests
            raise RuntimeError(f"HTTPAIModel request failed: {exc}") from exc

