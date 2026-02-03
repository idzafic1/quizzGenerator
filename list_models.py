
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv(".env")

api_key = os.getenv("AI_API_KEY")
if not api_key:
    print("No API key found in backend/.env")
    exit(1)

genai.configure(api_key=api_key)

print("Listing available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Chat Model: {m.name}")
        if 'embedContent' in m.supported_generation_methods:
            print(f"Embedding Model: {m.name}")
except Exception as e:
    print(f"Error listing models: {e}")
