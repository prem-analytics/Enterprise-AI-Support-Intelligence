
import os
from dotenv import load_dotenv
from groq import Groq

# Load credentials from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError(
        "GROQ_API_KEY is missing. Check your .env file."
    )

client = Groq(api_key=api_key)

print("\nChecking Groq authentication...")

models = client.models.list()

print("\nAuthentication successful!")
print("\nAvailable models:")

for model in models.data:
    print("-", model.id)

print("\nModel listing completed.")
