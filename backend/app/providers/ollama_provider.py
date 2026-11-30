
import httpx

from backend.app.providers.base_provider import BaseProvider


class OllamaProvider(BaseProvider):

    def __init__(self, base_url: str, model: str):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def generate(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> str:

        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        }

        try:
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=300.0
            )

            response.raise_for_status()

            result = response.json()
            content = result["message"]["content"]

            if not content.strip():
                raise RuntimeError("Ollama returned an empty response.")

            return content

        except httpx.HTTPError as exc:
            raise RuntimeError(
                f"Ollama provider failed: {exc}"
            ) from exc
