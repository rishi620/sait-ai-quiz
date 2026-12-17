# ai_generator.py
import json
from config import GEMINI_API_KEY
try:
    import google.generativeai as genai
except ImportError:
    genai = None

if genai and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def normalize_questions(questions, fallback_topic, fallback_count):
    """AI response ko safe quiz format mein normalize karo."""
    normalized = []

    if not isinstance(questions, list):
        return get_fallback_questions(fallback_topic, fallback_count)

    for item in questions:
        if not isinstance(item, dict):
            continue

        question_text = str(item.get("question", "")).strip()
        options = item.get("options", [])
        answer = str(item.get("answer", "")).strip().upper()

        if not question_text or not isinstance(options, list) or len(options) != 4:
            continue

        cleaned_options = [str(option).strip() for option in options]
        if any(not option for option in cleaned_options):
            continue

        if answer not in {"A", "B", "C", "D"}:
            continue

        normalized.append({
            "question": question_text,
            "options": cleaned_options,
            "answer": answer,
        })

    if normalized:
        return normalized

    return get_fallback_questions(fallback_topic, fallback_count)

def generate_questions(topic, num_questions=10, difficulty="medium"):
    """
    AI se questions generate karega
    """
    if not genai:
        print("AI package missing. Using fallback questions.")
        return get_fallback_questions(topic, num_questions)

    if not GEMINI_API_KEY:
        print("Gemini API key missing. Using fallback questions.")
        return get_fallback_questions(topic, num_questions)

    # Use a currently supported model name (ListModels shows these)
    model = genai.GenerativeModel("models/gemini-flash-latest")

    prompt = f"""
    You are an expert quiz generator. Generate {num_questions} high-quality multiple choice questions on the topic: "{topic}".
    
    Difficulty level: {difficulty}
    
    Rules:
    - Each question must have exactly 4 options (A, B, C, D)
    - Only one correct answer
    - Questions should be clear, accurate and educational
    - Do not repeat questions
    
    Return the response **strictly** in this JSON format (no extra text):
    [
        {{
            "question": "Question text here?",
            "options": ["A. option1", "B. option2", "C. option3", "D. option4"],
            "answer": "A"
        }}
    ]
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Clean JSON if needed
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()

        questions = json.loads(text)
        questions = normalize_questions(questions, topic, num_questions)
        
        # Validation
        if len(questions) < num_questions // 2:
            raise Exception("Kam questions generate hue")

        return questions

    except Exception as e:
        print(f"AI Error: {e}")
        # Fallback - Agar AI fail ho toh sample questions return karo (testing ke liye)
        return get_fallback_questions(topic, num_questions)


def get_fallback_questions(topic, num_questions):
    """Agar AI na chale toh yeh sample questions use honge"""
    print("Using fallback questions (AI failed)")
    fallback = []
    for i in range(num_questions):
        fallback.append({
            "question": f"Sample Question {i+1} on {topic}?",
            "options": ["A. Option A", "B. Option B", "C. Option C", "D. Option D"],
            "answer": "B"
        })
    return fallback