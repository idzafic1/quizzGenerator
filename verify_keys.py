
import google.generativeai as genai
import os
import time
from dotenv import load_dotenv

load_dotenv(".env")

KEY_1 = os.getenv("AI_API_KEY")
KEY_2 = os.getenv("AI_API_KEY_FALLBACK")

MODELS_TO_TEST = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-flash-latest"
]

def test_key(key_name, key_value):
    print(f"\n--- Testing {key_name} ---")
    if not key_value:
        print("❌ Key not found!")
        return

    genai.configure(api_key=key_value)
    
    for model_name in MODELS_TO_TEST:
        print(f"Testing model: {model_name}...", end=" ")
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content("Hello, reply with 'OK' if you see this.")
            print(f"✅ Success! Response: {response.text.strip()}")
            return  # Stop after first success to save quota
        except Exception as e:
            print(f"❌ Failed: {e}")
            if "404" in str(e):
                print("   (Model not found)")
            elif "429" in str(e):
                print("   (Rate/Quota Limited)")

print("Running API Key Verification...")
test_key("PRIMARY KEY", KEY_1)
test_key("FALLBACK KEY", KEY_2)
