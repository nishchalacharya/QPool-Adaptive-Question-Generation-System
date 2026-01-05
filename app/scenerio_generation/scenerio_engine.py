import os
import json
from groq import Groq
from dotenv import load_dotenv
import google.generativeai as genai
import logging
from qpool.core import logging_config


load_dotenv()

logger=logging.getLogger(__name__)


client = Groq(api_key=os.getenv("GROQ_API_KEY"))
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def safe_json_parse(text):
    text = text.strip().replace("```json", "").replace("```", "")
    try:
        return json.loads(text)
    except:
        return None
    


def generate_scenerio_based_question(question_text,scenerio_domain,complexity='moderate',n_variants=5):
    logger.info("Scenerio based question generator fxn is called")
    
    prompt =f"""
    You are an expert question generator.
    Create  EXACTLY {n_variants} scenerio-based questions for given domain.
    Each variation must maintain  the SAME answer as the original question.
    ORIGINAL QUESTION: {question_text}
    DOMAIN: {scenerio_domain}
    DIFFICULTY LEVEL : {complexity}
    
    QUALITY REQUIREMENTS (internal rules you must follow):
        - Preserve the core concept and correct answer.
        - Keep difficulty level the same.
        - Fit naturally within the domain.
        - Avoid adding new concepts, algorithms, or assumptions.
        - Ensure the scenario is realistic and contextually appropriate.
    
    IMPORTANT:
    These criteria must be followed INTERNALLY without explaining them.    
    
    ## OUTPUT FORMAT
     - Return ONLY a JSON array of strings.
     - No headings, no comments, no explanations.
     - Each variation must be a single clean scenario-based question.
    
    ## Example Output :
    Core Question: What is the time complexity of the binary search algorithm in a sorted dataset?
    Generate Variations :
    [
        "A hospital stores patient records in a sorted database by patient ID. To locate a specific patient quickly, which algorithm should be used, and what is its time complexity?",
        "A digital library organizes books by ISBN in ascending order. To find a specific book efficiently, which algorithm is appropriate, and what is its time complexity?",
        "An online store maintains a sorted list of product SKUs. To check if a product is available in stock, which algorithm should be applied, and what is its time complexity?",
        "A space research center keeps a sorted list of star coordinates. To locate a particular star efficiently, which algorithm is optimal, and what is its time complexity?",
        "A university database sorts student records by student number. To retrieve a student's information quickly, which algorithm is best suited, and what is its time complexity?"     
    ]
    Important: Return ONLY the JSON array, no additional text or explanations. 
    
    """
    response =client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=800      
    )
    text=response.choices[0].message.content.strip()
    parsed = safe_json_parse(text)
    if parsed is None:
        print("LLM output could not be parsed as JSON. Returning empty list.")
        logger.info("LLM output could not be parsed as JSON so returning empty list ")
        return []
    validated=[]
    for p in parsed:
        if isinstance(p,str):
            validated.append(p.strip())
        elif isinstance(p,dict) and 'scenario' in p:
            validated.append(str(p["scenario"]).strip())    
    logger.info("Scenerio based questions is generated so returning validated questions")
    return validated[:n_variants]

    
    
    
        


    # ## VALIDATION CRITERIA:
    # Before generating,validate those conditions:
    # - Concept Fidelity: Is the core concept preserved? 
    # - Answer Consistency: Does the answer remain unchanged for scenerio based questions with core question?
    # - Domain Fit: Is the scenerio natural and appropriate for the given domain?
    # - No Added Concepts:No new theories/algorithms/processes are introduced.
    # - Scenario Fit : Is the story realistic and relevant?
    # - Difficulty Preservation : Does it match the difficulty level of the original question ?