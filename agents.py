import os
import json
import streamlit as st
from functools import lru_cache

try:
    from google import genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

# 1. & 2. Try Streamlit secrets first, fallback to os.getenv, handle missing gracefully
try:
    API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY"))
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY")

# 3. Initialize client safely
client = None
if API_KEY and GENAI_AVAILABLE:
    try:
        client = genai.Client(api_key=API_KEY)
    except Exception as e:
        print(f"Failed to initialize Gemini Client: {e}")
        client = None

def generate_local_explanation(prompt):
    if "Predictions:" in prompt or "predictions" in prompt.lower():
        return (
            "**Fallback Explanation:**\n\n"
            "- **Winner:** Selected based on superior recent team form and win rate.\n"
            "- **Top Batsman & Bowler:** Chosen due to high batting averages and recent strike rates.\n"
            "- **Runs Range & Pitch:** Factored in whether the pitch is Flat, Balanced, or Spin/Pace friendly.\n"
            "\n*(Note: This is a static analysis because the AI quota was exceeded or disabled.)*"
        )
    else:
        return (
            "**Fallback MCQ Explanation:**\n\n"
            "This option was selected as the best choice based on statistical weighting of player averages, "
            "strike rates, or team historical forms compared to the other options.\n"
            "\n*(Note: This is a static analysis because the AI quota was exceeded or disabled.)*"
        )

@lru_cache(maxsize=128)
def generate_explanation(prompt):
    if client is None:
        return generate_local_explanation(prompt)
        
    try:
        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt
        )
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return generate_local_explanation(prompt)

def extract_mcq_from_image(image_bytes):
    if client is None:
        return None
        
    try:
        prompt = """
        Extract the multiple-choice question and its 4 options from this image.
        Format your response EXACTLY as a raw JSON object with the following keys, and nothing else:
        {
            "question": "the extracted question text",
            "option1": "the first option",
            "option2": "the second option",
            "option3": "the third option",
            "option4": "the fourth option"
        }
        Do not use markdown formatting like ```json. Return ONLY the raw JSON string.
        """
        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=[
                {"mime_type": "image/jpeg", "data": image_bytes},
                prompt
            ]
        )
        
        text = response.text.strip()
        if text.startswith('```json'):
            text = text[7:]
        if text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
            
        return json.loads(text.strip())
    except Exception as e:
        print(f"Vision API Error: {e}")
        return None
