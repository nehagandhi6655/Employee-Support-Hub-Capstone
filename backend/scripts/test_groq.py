import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import requests

from app.core.config import settings

if not settings.groq_api_key.strip() or not settings.groq_model.strip():
    raise SystemExit("Groq configuration is incomplete.")

response = requests.post(
    "https://api.groq.com/openai/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": settings.groq_model,
        "messages": [{"role": "user", "content": "Reply with: Groq connection successful."}],
        "max_completion_tokens": 40,
        "temperature": 0,
    },
    timeout=30,
)
response.raise_for_status()
print("Groq API: CONNECTED")
print("Model:", settings.groq_model)
print("Response:", response.json()["choices"][0]["message"]["content"])
