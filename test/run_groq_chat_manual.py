
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing.")

client = Groq(api_key=api_key)

print(f"Testing model: {model}")

response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "system",
            "content": (
                "You are an enterprise customer support "
                "intelligence assistant."
            )
        },
        {
            "role": "user",
            "content": (
                "A customer says: I cannot log in to my "
                "business account. Explain the first support "
                "steps in three concise bullet points."
            )
        }
    ],
    temperature=0.2,
    max_completion_tokens=300
)

print("\n===== GROQ AI RESPONSE =====\n")
print(response.choices[0].message.content)

print("\n===== USAGE =====")
print(response.usage)
print("\nGroq chat test successful!")
