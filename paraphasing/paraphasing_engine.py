import os
import json
from groq import Groq
from dotenv import load_dotenv
from paraphase_validation import validate_fib_text, create_math_fib_fallback

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_paraphases_groq(question_text, n_variants=5, tone="neutral", complexity="moderate"):
    """
    Generate paraphrased versions of a question using Groq LLM.
    Returns a clean list of paraphrased question strings.
    """
    prompt = f"""
You are an intelligent educational content generator.
Paraphrase the following question {n_variants} times.
Ensure that one of them is a 'fill-in-the-blank' version where a key concept is blanked.

Rules (IMPORTANT):
- Preserve placeholders like {{input_units}}, {{output_units}} (do not alter or blank them).
- Produce exactly one fill-in-the-blank (FIB) variant.
- The FIB must blank a meaningful content phrase, not prepositions or variables.
- Use exactly five underscores "_____" for the blank.
- Return STRICT JSON ONLY in this exact format:
[
  {{"type": "direct_rewording", "text": "..."}},
  {{"type": "instructional", "text": "..."}},
  {{"type": "scenario_based", "text": "..."}},
  {{"type": "passive_voice", "text": "..."}},
  {{"type": "fill_in_the_blank", "text": "..."}}
]

Question:
\"\"\"{question_text}\"\"\"

Tone: {tone}
Complexity: {complexity}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
        max_tokens=400
    )

    text = response.choices[0].message.content.strip()

    # ✅ Try parsing as JSON
    try:
        parsed = json.loads(text)
        paraphrases = [entry["text"] for entry in parsed if "text" in entry]
    except Exception:
        # Cleanup fallback for cases where LLM includes ```json blocks or text
        text = text.replace("```json", "").replace("```", "").strip()
        if text.startswith("[") and text.endswith("]"):
            try:
                parsed = json.loads(text)
                paraphrases = [entry["text"] for entry in parsed if "text" in entry]
            except Exception:
                paraphrases = [line.strip("-• ") for line in text.split("\n") if line.strip()]
        else:
            paraphrases = [line.strip("-• ") for line in text.split("\n") if line.strip()]

    # ✅ Ensure exactly one valid FIB
    fibs = [p for p in paraphrases if "____" in p]
    if not fibs:
        paraphrases.append(create_math_fib_fallback(question_text))
    elif len(fibs) > 1:
        # Keep only first valid one
        paraphrases = [p for p in paraphrases if "____" not in p] + [fibs[0]]

    # ✅ Validate FIB semantics
    valid_fibs = [p for p in paraphrases if validate_fib_text(p, question_text)]
    if not valid_fibs:
        paraphrases.append(create_math_fib_fallback(question_text))

    return paraphrases
