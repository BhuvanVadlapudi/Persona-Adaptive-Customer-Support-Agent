
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ API key not found! Check your .env file.")
else:
    print("✅ API key loaded successfully!")

# Quick test call
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")
response = model.generate_content("Say hello in one sentence.")
print("✅ Gemini API working!")
print("Response:", response.text)