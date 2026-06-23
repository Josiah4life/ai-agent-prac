import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

print("Models that support text generation (generateContent):\n")
for m in client.models.list():
    if "generateContent" in m.supported_actions:
        print(f"- {m.name}")