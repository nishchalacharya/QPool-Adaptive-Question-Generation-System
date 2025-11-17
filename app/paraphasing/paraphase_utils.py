from difflib import SequenceMatcher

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


def evaluate_paraphrase_quality(original,paraphrases):
    """
    Placeholder: simple similarity metric or heuristic evaluation (optional extension).
    For now, returns number of paraphrases generated.
    """
    similarities = [SequenceMatcher(None, original, p).ratio() for p in paraphrases]
    avg_sim = sum(similarities) / len(similarities) if similarities else 0
    
    
    return {
        "original":original,
        "total_variants":len(paraphrases),
        "avg_similarity": round(avg_sim, 3)
    }
    