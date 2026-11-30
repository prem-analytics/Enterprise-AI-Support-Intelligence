
class ProviderManager:

    def __init__(
        self,
        providers: dict,
        fallback_enabled: bool = True,
        fallback_provider: str = "ollama"
    ):
        self.providers = providers
        self.fallback_enabled = fallback_enabled
        self.fallback_provider = fallback_provider

    def generate(
        self,
        provider_name: str,
        system_prompt: str,
        user_prompt: str,
        fallback_provider: str = None
    ) -> dict:

        if provider_name not in self.providers:
            raise ValueError(
                f"Unknown provider: {provider_name}"
            )

        primary = self.providers[provider_name]

        try:
            result = primary.generate(
                system_prompt,
                user_prompt
            )

            return {
                "response": result,
                "provider_used": provider_name,
                "fallback_used": False
            }

        except Exception as primary_error:

            if not self.fallback_enabled:
                raise RuntimeError(
                    f"Primary provider failed: {primary_error}"
                ) from primary_error

            selected_fallback = (
                fallback_provider or self.fallback_provider
            )

            if selected_fallback == provider_name:
                raise RuntimeError(
                    f"Fallback provider '{selected_fallback}' "
                    "is the same as the failed primary provider."
                ) from primary_error

            fallback = self.providers.get(selected_fallback)

            if fallback is None:
                raise RuntimeError(
                    f"Fallback provider '{selected_fallback}' "
                    "is not configured."
                ) from primary_error

            try:
                result = fallback.generate(
                    system_prompt,
                    user_prompt
                )

                return {
                    "response": result,
                    "provider_used": selected_fallback,
                    "fallback_used": True,
                    "primary_error": str(primary_error)
                }

            except Exception as fallback_error:
                raise RuntimeError(
                    "Both primary and fallback providers failed. "
                    f"Primary: {primary_error}. "
                    f"Fallback: {fallback_error}"
                ) from fallback_error
