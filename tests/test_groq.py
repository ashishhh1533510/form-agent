"""Quick test: can we talk to Groq?"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# Groq is OpenAI-compatible — same SDK, just a different base_url
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

response = client.chat.completions.create(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    messages=[
        {"role": "user", "content": "Say hello in exactly 5 words."},
    ],
)

print("✅ Groq responded:")
print(response.choices[0].message.content)
print(f"\nModel used: {response.model}")
print(f"Tokens: {response.usage.total_tokens}")
