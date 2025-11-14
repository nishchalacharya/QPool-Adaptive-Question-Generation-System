import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def safe_json_parse(text):
    text = text.strip().replace("```json", "").replace("```", "")
    try:
        return json.loads(text)
    except:
        return None
def generate_paraphrases_groq(question_text, n_variants=5, tone="neutral", complexity="moderate"):
    prompt = f"""
You are an expert question paraphraser. Given the following question, generate {n_variants} paraphrased versions of it. 
The paraphrases should maintain the original meaning but vary in wording and structure. 
Use a {tone} tone and {complexity} linguistic complexity.
Maintain similar complexity to the original question.

Question: "{question_text}"

Generate diverse paraphrases using these approaches:
- Direct Rewording
- Passive Voice  
- Application-oriented
- Comparative Framing
- Instructional Tone
- Scenario-based
- Fill-in-the-blank style (use "______" for blanks)

Return ONLY a JSON array of strings, where each string is a paraphrased version.

Example Output:
[
    "In a sorted list, how efficient is the binary search algorithm in terms of time complexity?",
    "The time complexity of binary search applied to a sorted array is best described as what?",
    "When searching through a sorted collection of data, which algorithm offers logarithmic time performance?",
    "Compared to linear search, what is the time complexity advantage of using binary search on a sorted dataset?",
    "Suppose you're implementing binary search on a sorted array. What time complexity should you expect?"
]

Important: Return ONLY the JSON array, no additional text or explanations.
"""
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=500
    )

    text = response.choices[0].message.content.strip()
    parsed = safe_json_parse(text)
    
    if parsed and isinstance(parsed, list):
        return [p.strip() for p in parsed if p.strip()][:n_variants]
    
    return []