import os
import json
import uuid
from dotenv import load_dotenv
from groq import Groq


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL_NAME = "llama-3.3-70b-versatile"



def safe_json_parse(text: str):
    """
    Safely parse LLM JSON output.
    """
    if not text:
        return None

    text = text.strip().replace("```json", "").replace("```", "")

    try:
        return json.loads(text)
    except Exception as e:
        print("JSON parse error:", e)
        print("Raw output:", text)
        return None




def build_mcq_prompt(topic: str) -> str:
    return f"""
    You are generating exam-grade scenario-based MCQs that test deep reasoning
    about system behavior under non-ideal conditions.

    Topic: {topic}

    Task:
    Create EXACTLY ONE scenario-based multiple-choice question.

    Scenario rules:
        - Describe a realistic system, data pipeline, or ML setup.
        - Introduce ONE non-ideal condition (e.g., scale, skew, retries, drift,
        partial failure, truncation, latency, or concurrency).
        - Hide EXACTLY ONE behavioral or architectural bottleneck.
        - Do NOT name the bottleneck explicitly.
        - The question must require reasoning about behavior, not recall.

    Answer rules:
        - Generate ONE correct explanation that depends ONLY on the hidden bottleneck.
        - Generate THREE incorrect but plausible explanations.
        - Each incorrect explanation must represent a DIFFERENT and SPECIFIC misconception.
        - All four explanations must:
            - Be at the same abstraction level
            - Be similar in length, tone, and confidence
            - Sound reasonable to a strong but imperfect candidate
        - No explanation may be partially correct.

    Output rules:
    - Output STRICTLY valid JSON.
    - Do NOT include labels (A/B/C/D).
    - Do NOT include any text outside JSON.

    JSON format:
    {{
    "question": "...",
    "correct_answer": {{
        "text": "..."
    }},
    "distractors": [
        {{
        "text": "...",
        "misconception": "..."
        }},
        {{
        "text": "...",
        "misconception": "..."
        }},
        {{
        "text": "...",
        "misconception": "..."
        }}
    ]
    }}
    """



def build_mcq_record(topic: str, mcq_json: dict) -> dict:
    """
    Convert parsed LLM JSON into a normalized MCQ record.
    """
    return {
        "id": f"q_{uuid.uuid4().hex[:8]}",
        "topic": topic,
        "type": "scenario_mcq",
        "question": mcq_json["question"],
        "correct_answer": {
            "id": "opt_correct",
            "text": mcq_json["correct_answer"]["text"]
        },
        "distractors": [
            {
                "id": f"opt_d{i+1}",
                "text": d["text"],
                "misconception": d["misconception"]
            }
            for i, d in enumerate(mcq_json["distractors"])
        ]
    }

def generate_qvariant_mcq(topic: str, n_variants: int = 1):
    """
    Generate scenario-based MCQs for a given topic.
    """
    mcqs = []
    prompt = build_mcq_prompt(topic)

    for _ in range(n_variants):
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a senior systems interviewer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            max_tokens=600
        )

        raw = response.choices[0].message.content
        print("\n================ RAW MODEL OUTPUT ================\n")
        print(raw)
        print("\n==================================================\n")
        parsed = safe_json_parse(raw)

        if not parsed:
            continue

        mcq = build_mcq_record(topic, parsed)
        mcqs.append(mcq)

    return mcqs
