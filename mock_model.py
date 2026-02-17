from .ai_model import AIModel
from typing import Optional


class MockAIModel(AIModel):
    """A simple deterministic mock AI model for testing.

    The mock will implement a few simple behaviors:
    - If the prompt contains "repeat:", it echoes the rest after the colon.
    - If the prompt contains "error:", it raises a RuntimeError (used in tests).
    - If the prompt contains "empty", it returns an empty string.
    - Otherwise it returns a predictable transformation of the prompt.
    """

    def generate(self, prompt: str, timeout: Optional[float] = None) -> str:
        if "error:" in prompt:
            raise RuntimeError("mock model simulated error")
        if "empty" in prompt:
            return ""
        if "repeat:" in prompt:
            return prompt.split("repeat:", 1)[1].strip()
        # predictable transformation
        return f"MOCK-RESPONSE: {prompt.strip()}"

