# paraphrase_manager.py
import json
from paraphasing_engine import generate_paraphases_groq
from paraphase_utils import map_difficulty_to_complexity, evaluate_paraphrase_quality

def load_core_questions(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_paraphrased_questions(output_path, data):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def paraphrase_all_questions(core_path, output_path, n_variants=5):
    core_questions = load_core_questions(core_path)
    paraphrased_dataset = []

    for q in core_questions:
        complexity = map_difficulty_to_complexity(q['difficulty'])
        print(f" Paraphrasing {q['core_id']} ({complexity})...")

        paraphrases = generate_paraphases_groq(
            q["stem"],
            n_variants=n_variants,
            tone="neutral",
            complexity=complexity
        )

        result = {
            "core_id": q["core_id"],
            "original_stem": q["stem"],
            "paraphrased_versions": paraphrases,
            "difficulty": q["difficulty"],
            "type": q["type"],
            "concept_tag": q["concept_tag"],
            "quality_metrics": evaluate_paraphrase_quality(q["stem"], paraphrases)
        }
        paraphrased_dataset.append(result)

    save_paraphrased_questions(output_path, paraphrased_dataset)
    print(f"\n✅ Paraphrased dataset saved to {output_path}")

if __name__ == "__main__":
    core_path = "../data/core.json"
    output_path = "../data/paraphrased_questions.json"
    paraphrase_all_questions(core_path, output_path, n_variants=5)
