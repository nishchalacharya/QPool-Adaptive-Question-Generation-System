import os 
from groq import Groq 
from dotenv import load_dotenv 

load_dotenv()

client=Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL_NAME="llama-3.3-70b-versatile"

def generate_unfamiliar_context(topic,n_variants=1):
    prompt = f"""
        You are generating interview-style, exam-preparation questions that test
    problem-solving ability in unfamiliar contexts — not factual recall,
    definitions, formulas, or implementation steps.

    Topic: {topic}

    Your task:
    Design EXACTLY ONE scenario-based question.

    The question must:
        - Appear simple or realistic on the surface.
        - Hide ONE critical system-level or behavioral bottleneck.
        - Place the learner in a non-ideal, non-training, or degraded condition.
        - Require reasoning about behavior under changed constraints (scale, skew,
        latency, truncation, retries, partial failure, drift, or aggregation).
        - Be framed around a realistic failure, anomaly, or unexpected outcome.
        - Require explanation or reasoning — not a one-phrase or name-the-concept answer.

    Do NOT:
        - Ask for definitions, advantages, benefits, or implementation steps.
        - Ask “what is X” or “how does X work”.
        - Allow the question to be answered correctly by naming a concept alone.

    Before producing the final question, internally verify (DO NOT show this):
        - The system boundary being stressed (e.g., latency, consistency, memory, bias).
        - The trigger event causing failure (e.g., scale spike, skew, retries, truncation).
        - The most likely wrong but confident answer an average candidate would give.
        - The single key insight that disproves that wrong intuition.
        - That the question requires at least 2–3 reasoning steps.
        - That at least two plausible but incorrect explanations exist.

    If the topic already includes a stress condition, use it.
    If not, infer ONE appropriate stress condition automatically.

    Output ONLY the question.
    Do NOT include explanations, hints, answers, or analysis.
    
    """
    questions =[]
    for _ in range(n_variants):
        response =client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{
                "role":"system","content":"You are a senior system inteviewer."},
                {"role":"user","content":prompt}
                ],
            temperature=0.4,
            max_tokens=300,
        )
        questions.append(response.choices[0].message.content.strip())
    
    return questions    
    

    
    
    