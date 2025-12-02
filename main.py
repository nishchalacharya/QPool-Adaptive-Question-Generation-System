# src/main.py
import json
from app.template_generation.template_engine import render_template
from app.template_generation.combinator import generate_combinations_of_data as generate_combinations
from app.template_generation.formula_evaluator import evaluate_Formula as evaluate_formula

def load_templates(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_generated(data, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def generate_questions(template_file, output_file):
    templates = load_templates(template_file)[:15]
    generated = []

    for t in templates:
        if "variables" in t:
            combos = generate_combinations(t["variables"])
            for combo in combos:
                stem = render_template(t["stem"], combo)
                if "answer_formula" in t:
                    formula = render_template(t["answer_formula"], combo)
                    correct = evaluate_formula(formula)
                else:
                    correct = t.get("answer", "")
                
                generated.append({
                    "core_id": t["core_id"],
                    "question": stem,
                    "variables": combo,
                    "answer": correct,
                    "type": t["type"],
                    "concept_tag": t["concept_tag"],
                    "difficulty": t["difficulty"]
                })
        else:
            generated.append({
                "core_id": t["core_id"],
                "question": t["stem"],
                "answer": t["answer"],
                "type": t["type"],
                "concept_tag": t["concept_tag"],
                "difficulty": t["difficulty"]
            })

    save_generated(generated, output_file)
    print(f" Generated {len(generated)} questions and saved to {output_file}")

if __name__ == "__main__":
    generate_questions("./data/core.json", "outputs/template_based/generated_core_questions.json")
