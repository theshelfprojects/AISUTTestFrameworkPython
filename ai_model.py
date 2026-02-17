from abc import ABC, abstractmethod
from typing import Optional


class AIModel(ABC):
    """Abstract interface for an AI model used by the test framework.

    Implementations should provide a synchronous `generate` method which returns
    a text response for a given prompt. Timeouts and streaming are out of scope
    for this small demo; implementers may emulate them for testing.
    """

    @abstractmethod
    def generate(self, prompt: str, timeout: Optional[float] = None) -> str:
        """Generate a text response for `prompt`.

        Args:
            prompt: input prompt string.
            timeout: optional timeout in seconds (implementations may ignore it).

        Returns:
            A generated string response.
        """
        raise NotImplementedError

