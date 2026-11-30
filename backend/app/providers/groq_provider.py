
import httpx

from backend.app.providers.base_provider import BaseProvider


class GroqProvider(BaseProvider):

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    def generate(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> str:

        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            "temperature": 0.2,
            "max_completion_tokens": 1500,
            "reasoning_effort": "low",
            "reasoning_format": "hidden",
            "response_format": {
                "type": "json_object"
            }
        }

        try:
            response = httpx.post(
                url,
                headers=headers,
                json=payload,
                timeout=90.0
            )

            response.raise_for_status()

            result = response.json()
            choice = result["choices"][0]

            if choice["finish_reason"] == "length":
                raise RuntimeError(
                    "Groq response was truncated by the token limit."
                )

            content = choice["message"]["content"]

            if not content or not content.strip():
                raise RuntimeError(
                    "Groq returned an empty response."
                )

            return content

        except httpx.HTTPError as exc:
            raise RuntimeError(
                f"Groq provider failed: {exc}"
            ) from exc
