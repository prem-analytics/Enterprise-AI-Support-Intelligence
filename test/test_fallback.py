from backend.app.providers.provider_manager import ProviderManager


class WorkingProvider:

    def generate(self, system_prompt, user_prompt):
        return "Fallback AI response generated successfully."


class FailingProvider:

    def generate(self, system_prompt, user_prompt):
        raise RuntimeError("Simulated Groq service unavailable.")


def test_provider_manager_uses_fallback_when_primary_fails():

    providers = {
        "groq": FailingProvider(),
        "ollama": WorkingProvider()
    }

    manager = ProviderManager(
        providers=providers,
        fallback_enabled=True,
        fallback_provider="ollama"
    )

    result = manager.generate(
        provider_name="groq",
        system_prompt="You are a support assistant.",
        user_prompt="Customer cannot access their account."
    )

    assert result["provider_used"] == "ollama"
    assert result["fallback_used"] is True

    assert result["response"] == (
        "Fallback AI response generated successfully."
    )

    assert result["primary_error"]
