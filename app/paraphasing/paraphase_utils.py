from sentence_transformers import SentenceTransformer, util

def map_difficulty_to_complexity(level):
    """
    Maps question difficulty(from JSON) to paraphrasing  lingistic complexity
    
    """
    mapping={
        
        "easy":"basic",
        "medium":"moderate",
        "hard":"advance"
    }
    
    return mapping.get(level,"moderate")

from sentence_transformers import SentenceTransformer, util

# Load model once globally (IMPORTANT for speed)
model = SentenceTransformer("all-MiniLM-L6-v2")

def evaluate_paraphrase_quality(original, paraphrases):
    """
    Evaluates paraphrases using Sentence Transformer embeddings + cosine similarity
    """

    if not paraphrases:
        return {
            "original": original,
            "total_variants": 0,
            "avg_similarity": 0
        }

    # Encode sentences
    original_embedding = model.encode(original, convert_to_tensor=True)
    paraphrase_embeddings = model.encode(paraphrases, convert_to_tensor=True)

    # Calculate cosine similarities
    similarities = util.cos_sim(original_embedding, paraphrase_embeddings)[0]

    avg_sim = similarities.mean().item()

    return {
        "original": original,
        "total_variants": len(paraphrases),
        "avg_similarity": round(avg_sim, 3)
    }
