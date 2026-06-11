import time
from typing import Optional

from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger()


class AIProcessor:
    def __init__(self, provider: Optional[str] = None, model: Optional[str] = None):
        self.provider = (provider or settings.ai_provider).lower()
        self.model = model or settings.ai_model
        self._client = None

    @property
    def client(self):
        if self._client is None:
            if self.provider == "openai":
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(api_key=settings.openai_api_key)
            elif self.provider == "anthropic":
                from anthropic import AsyncAnthropic
                self._client = AsyncAnthropic(api_key=settings.anthropic_api_key)
            else:
                raise ValueError(f"Unsupported AI provider: {self.provider}")
        return self._client

    async def process(self, text: str, prompt: str) -> dict:
        start_time = time.time()
        system_prompt = "You are an AI document processing assistant. Process the document text according to the user's instructions."

        try:
            if self.provider == "openai":
                result = await self._process_openai(text, prompt, system_prompt)
            elif self.provider == "anthropic":
                result = await self._process_anthropic(text, prompt, system_prompt)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")

            processing_time = int((time.time() - start_time) * 1000)
            result["processing_time_ms"] = processing_time

            logger.info(
                f"AI processing completed: provider={self.provider}, "
                f"model={self.model}, tokens={result.get('tokens_used')}, "
                f"time={processing_time}ms"
            )

            return result

        except Exception as e:
            logger.error(f"AI processing failed: {str(e)}")
            raise

    async def _process_openai(self, text: str, prompt: str, system_prompt: str) -> dict:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"{prompt}\n\nDocument text:\n{text[:100000]}"},
            ],
            temperature=0.3,
            max_tokens=4096,
        )
        return {
            "processed_text": response.choices[0].message.content,
            "tokens_used": response.usage.total_tokens if response.usage else None,
            "provider": self.provider,
            "model": self.model,
        }

    async def _process_anthropic(self, text: str, prompt: str, system_prompt: str) -> dict:
        response = await self.client.messages.create(
            model=self.model,
            system=system_prompt,
            messages=[
                {"role": "user", "content": f"{prompt}\n\nDocument text:\n{text[:100000]}"},
            ],
            temperature=0.3,
            max_tokens=4096,
        )
        return {
            "processed_text": response.content[0].text,
            "tokens_used": response.usage.input_tokens + response.usage.output_tokens if response.usage else None,
            "provider": self.provider,
            "model": self.model,
        }
