# paraphrase_manager.py
import json
import time
from paraphasing_engine import generate_paraphrases_groq,generate_paraphrases_gemini
from paraphase_utils import map_difficulty_to_complexity, evaluate_paraphrase_quality

def load_core_questions(path):
    """Load JSON questions"""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_paraphrased_questions(output_path, data):
    """Save results to JSON"""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def paraphrase_all_questions(core_path, output_path, n_variants=5):
    """
    Simple main function:
    1. Load JSON
    2. Call paraphrase function for each question  
    3. Save results
    """
    # Load questions
    core_questions = load_core_questions(core_path)[:20]
    paraphrased_dataset = []

    print(f"Starting paraphrasing for {len(core_questions)} questions...")

    # Process each question
    for i, q in enumerate(core_questions):
        print(f"Processing {i+1}/{len(core_questions)}: {q['core_id']}")
        
        # Get complexity level
        # complexity = map_difficulty_to_complexity(q['difficulty'])
        
        # Generate paraphrases
        paraphrases = generate_paraphrases_gemini(
            q["original_stem"],
            n_variants=n_variants,
            tone="neutral",
            complexity="moderate"
        )

        # Build result
        result = {
            "core_id": q["core_id"],
            "original_stem": q["original_stem"],
            "original_answer": q.get("answer", q.get("answer_formula", "")),
            "paraphrased_versions": paraphrases,
            "difficulty": q.get("difficulty", "medium"),
            "type": q["type"],
            "concept_tag": q["concept_tag"],
            "quality_metrics": evaluate_paraphrase_quality(q["original_stem"], paraphrases)
        }
        
        paraphrased_dataset.append(result)
        
        # Small delay to avoid rate limits
        time.sleep(2)

    # Save results
    save_paraphrased_questions(output_path, paraphrased_dataset)
    print(f" Done! Saved {len(paraphrased_dataset)} questions to {output_path}")

if __name__ == "__main__":
    
    paraphrase_all_questions(
        core_path="../../data/scraped_data/final1_questions_data.json", #input path for core questions to generate paraphrases
        output_path="../../outputs/paraphrasing_based/scraped_questions_gemini.json", #output path for paraphrased questions
        n_variants=5
    )