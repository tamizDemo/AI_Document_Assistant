from dataclasses import dataclass
from typing import List, Optional

from backend.app.core.config import get_settings

try:
    from llama_index.llms.openai import OpenAI
except Exception:  # pragma: no cover - optional dependency
    OpenAI = None


@dataclass
class LLMResponse:
    text: str
    citations: Optional[List[dict]] = None
    metadata: Optional[dict] = None


class LLMClient:
    """Thin abstraction above the LLM provider so we can swap implementations."""

    def __init__(self):
        self.settings = get_settings()
        if OpenAI and self.settings.openai_api_key:
            self._llm = OpenAI(model=self.settings.llm_model_name, api_key=self.settings.openai_api_key)
        else:  # pragma: no cover - exercised only when dependency missing
            self._llm = None

    def complete(self, prompt: str, **kwargs) -> LLMResponse:
        if self._llm:
            completion = self._llm.complete(prompt, **kwargs)
            return LLMResponse(text=completion.text, metadata={"provider": "openai"})
        # Fallback primarily for local dev without credentials
        return LLMResponse(
            text="LLM provider is not configured. Please set OPENAI_API_KEY.",
            metadata={"provider": "mock"},
        )
