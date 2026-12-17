import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from google import genai
from app.core.config import settings

client = genai.Client(api_key=settings.gemini_api_key)

try:
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents="Reply with exactly: Gemini connection successful."
    )
    print("Gemini API: CONNECTED")
    print("Model:", settings.gemini_model)
    print("Response:", response.text)
except Exception as error:
    print("Gemini connection failed.")
    print("Error type:", type(error).__name__)
    print("Details:", str(error)[:500])
