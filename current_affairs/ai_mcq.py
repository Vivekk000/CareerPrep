import json
import requests
from django.conf import settings


def generate_mcq_from_news(title, description, language="en"):
    if language == "hi":
        lang_text = "Hindi"
    else:
        lang_text = "English"

    prompt = f"""
Create 1 exam-focused current affairs MCQ in {lang_text}.

News Title:
{title}

News Description:
{description}

Return ONLY valid JSON. No markdown. No extra text.

JSON format:
{{
  "question": "",
  "option1": "",
  "option2": "",
  "option3": "",
  "option4": "",
  "correct_answer": "option1",
  "explanation": ""
}}
"""
    print("OPENROUTER KEY:", settings.OPENROUTER_API_KEY)
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://127.0.0.1:8000",
            "X-Title": "CareerPrep",
        },
        json={
            "model": "nvidia/nemotron-3-super-120b-a12b:free",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3
        },
        timeout=60
    )

    if response.status_code != 200:
        raise Exception(f"OpenRouter Error: {response.status_code} | {response.text}")

    data = response.json()
    text = data["choices"][0]["message"]["content"].strip()

    if text.startswith("```"):
        text = text.replace("```json", "").replace("```", "").strip()

    return json.loads(text)