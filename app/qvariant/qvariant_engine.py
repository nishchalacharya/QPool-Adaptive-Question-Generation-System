# import os
# import google.generativeai as genai
# from dotenv import load_dotenv

# load_dotenv()

# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# model = genai.GenerativeModel(
#     model_name="gemini-2.5-flash",
#     generation_config={
#         "temperature": 0.4,
#         "max_output_tokens": 300,
#     }
# )


# def generate_qvariant_unfamiliar_context(topic, n_variants=1):
#     prompt = f"""
# You are generating interview-style scenario questions that test deep understanding,
# not factual recall, definitions, or mathematical derivations.

# Topic: {topic}

# Design ONE question with these constraints:
# - The question must appear simple but hide a critical system-level or behavioral bottleneck.
# - Most average candidates should give a plausible but incorrect answer.
# - The correct answer must hinge on ONE architectural or behavioral property.
# - Do NOT ask for definitions, benefits, or implementation details.
# - Frame the question around a realistic failure, scaling limit, or deployment constraint.
# - The question must test behavior outside training, ideal, or nominal conditions.

# Before producing the final question, internally verify that:
# - Naming optimizations or advantages alone would not be sufficient to answer correctly.
# - The key insight involves how the system behaves under changed constraints.

# Do NOT show this verification.
# Output ONLY the question.
# """

#     questions = []

#     for _ in range(n_variants):
#         response = model.generate_content(prompt)
#         questions.append(response.text.strip())

#     return questions






import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL_NAME = "llama-3.3-70b-versatile"


# def generate_qvariant_unfamiliar_context(topic, n_variants=1):
#     prompt = f"""
# You are generating interview-style scenario questions that test deep understanding,
# not factual recall, definitions, or mathematical derivations.

# Topic: {topic}

# Design ONE question with these constraints:
# - The question must appear simple but hide a critical system-level or behavioral bottleneck.
# - Most average candidates should give a plausible but incorrect answer.
# - The correct answer must hinge on ONE architectural or behavioral property.
# - Do NOT ask for definitions, benefits, or implementation details.
# - Frame the question around a realistic failure, scaling limit, or deployment constraint.
# - The question must test behavior outside training, ideal, or nominal conditions.

# Before producing the final question, internally verify that:
# - Naming optimizations or advantages alone would not be sufficient to answer correctly.
# - The key insight involves how the system behaves under changed constraints.

# Do NOT show this verification.
# Output ONLY the question.
# """

def generate_qvariant_unfamiliar_context(topic, n_variants=1):
    prompt = f"""
You are generating interview-style scenario questions that test deep understanding,
not factual recall, definitions, or mathematical derivations.

Scenario Focus (do not expand beyond this):
{topic}

Design ONE question with these constraints:
- The question must appear simple but hide a single critical system-level or behavioral bottleneck.
- Most average candidates should give a plausible but incorrect answer.
- The correct answer must hinge on ONE architectural or behavioral property only.
- Do NOT ask for definitions, benefits, or implementation details.
- Frame the question around a realistic failure, scaling limit, or deployment constraint.
- The question must test behavior outside training, ideal, or nominal conditions.

Hard constraints:
- Do NOT introduce additional failure modes beyond the Scenario Focus.
- Do NOT mention optimizations, tradeoffs, or best practices explicitly.
- The question must force reasoning about runtime behavior.

Do NOT show any reasoning or checks.
Output ONLY the question.
"""

    questions = []

    for _ in range(n_variants):
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a senior systems interviewer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            max_tokens=300,
        )

        questions.append(response.choices[0].message.content.strip())

    return questions

