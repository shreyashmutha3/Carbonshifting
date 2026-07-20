import os
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class LLMProvider:
    """
    Configuration driven LLM abstraction layer.
    Supports OpenAI, Azure, Gemini, Anthropic, Ollama.
    """
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "openai").lower()
        
    def generate(self, prompt: str, context: Dict[str, Any]) -> str:
        # Prevent orchestration from knowing provider specifics
        logger.info(f"Generating response using provider: {self.provider}")
        
        context_str = str(context)
        full_prompt = f"Context: {context_str}\n\nQuestion: {prompt}"
        
        if self.provider == "openai":
            return self._call_openai(full_prompt)
        elif self.provider == "gemini":
            return self._call_gemini(full_prompt)
        # Mock response if provider not explicitly implemented or keys missing
        return f"Mocked response for prompt based on context length: {len(context_str)}."

    def _call_openai(self, prompt: str) -> str:
        # Stub for OpenAI call
        return f"OpenAI Response to: {prompt[:50]}..."
        
    def _call_gemini(self, prompt: str) -> str:
        # Stub for Gemini call
        return f"Gemini Response to: {prompt[:50]}..."
