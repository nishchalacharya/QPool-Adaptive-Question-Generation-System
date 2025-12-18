# # agents/validator.py
# from typing import List, Dict
# from utils import text_similarity, remove_duplicates

# class Validator:
#     """Validates and ranks distractors for 3-agent system."""
    
#     def __init__(self, min_similarity: float = 0.1, max_similarity: float = 0.95,
#                  min_length: int = 5, max_length: int = 500):
#         """Initialize validator with configurable parameters."""
#         self.min_similarity = min_similarity
#         self.max_similarity = max_similarity
#         self.min_length = min_length
#         self.max_length = max_length
    
#     def filter_and_rank(self, distractors: List[Dict], correct_answer: str, 
#                        max_distractors: int = 4, question_type: str = "") -> List[Dict]:
#         """Filter and rank distractors."""
#         if not distractors:
#             return []
        
#         # Basic filtering
#         valid = []
#         seen = set()
        
#         for d in distractors:
#             text = d.get("text", "").strip()
#             dtype = d.get("type", "")
            
#             if not text or text.lower() == correct_answer.lower():
#                 continue
            
#             if text in seen:
#                 continue
#             seen.add(text)
            
#             # Length check
#             if dtype == "numeric_error":
#                 if len(text) < 1:
#                     continue
#             else:
#                 if len(text) < 10:
#                     continue
            
#             valid.append(d)
        
#         # If fewer than needed, return them
#         if len(valid) <= max_distractors:
#             return valid[:max_distractors]
        
#         # Smart ranking based on question type
#         if question_type == "mathematical":
#             return self._rank_mathematical(valid, max_distractors)
#         else:
#             return self._rank_conceptual(valid, max_distractors)
    
#     def _rank_mathematical(self, distractors: List[Dict], max_distractors: int) -> List[Dict]:
#         """Math questions: numeric errors first."""
#         numeric = [d for d in distractors if d.get("type") == "numeric_error"]
#         misconceptions = [d for d in distractors if d.get("type") == "misconception"]
#         similarities = [d for d in distractors if d.get("type") == "similarity"]
        
#         ranked = []
        
#         # 1. Take 3-4 numeric errors
#         for num_err in numeric[:4]:
#             if len(ranked) >= max_distractors:
#                 break
#             ranked.append(num_err)
        
#         # 2. Add misconceptions
#         for mc in misconceptions:
#             if len(ranked) >= max_distractors:
#                 break
#             ranked.append(mc)
        
#         # 3. Add similarities if space
#         for sim in similarities:
#             if len(ranked) >= max_distractors:
#                 break
#             ranked.append(sim)
        
#         return ranked[:max_distractors]
    
#     def _rank_conceptual(self, distractors: List[Dict], max_distractors: int) -> List[Dict]:
#         """Conceptual questions: mix of misconceptions and similarities."""
#         misconceptions = [d for d in distractors if d.get("type") == "misconception"]
#         similarities = [d for d in distractors if d.get("type") == "similarity"]
        
#         ranked = []
        
#         # Aim for 2-3 misconceptions, 1-2 similarities
#         for mc in misconceptions[:3]:
#             if len(ranked) >= max_distractors:
#                 break
#             ranked.append(mc)
        
#         for sim in similarities[:2]:
#             if len(ranked) >= max_distractors:
#                 break
#             ranked.append(sim)
        
#         return ranked[:max_distractors]











# agents/validator.py
from typing import List, Dict, Any
from utils import text_similarity

class Validator:
    def __init__(self, min_similarity: float = 0.15, max_similarity: float = 0.9, min_words: int = 1, max_words: int = 50):
        self.min_similarity = min_similarity
        self.max_similarity = max_similarity
        self.min_words = min_words
        self.max_words = max_words

    def filter_and_rank(self, distractors: List[Any], correct_answer: str, max_distractors: int = 4, question_type: str = "") -> List[Dict]:
        """Filter and rank distractors, handling both dict and string inputs."""
        if not distractors:
            return []

        seen = set()
        cleaned = []
        
        for d in distractors:
            # Handle both dict and string distractors
            if isinstance(d, dict):
                # Extract text from dictionary
                text = d.get("text", "")
                if not isinstance(text, str):
                    text = str(text)
                text = text.strip()
                
                # Create a clean copy of the dict
                distractor_dict = d.copy()
                distractor_dict["text"] = text
                
            elif isinstance(d, str):
                # Convert string to dict
                text = d.strip()
                distractor_dict = {
                    "text": text,
                    "type": "similarity",
                    "source": "unknown",
                    "rationale": "Auto-converted from string"
                }
            else:
                # Skip non-dict, non-string items
                continue
            
            # Skip empty text
            if not text:
                continue
            
            # Skip duplicates
            key = text.lower()
            if key in seen:
                continue
            seen.add(key)
            
            # Skip if identical to correct answer
            if key == correct_answer.lower().strip():
                continue
            
            # Check word count
            words = len(text.split())
            if words < self.min_words or words > self.max_words:
                continue
            
            # Calculate similarity
            sim = text_similarity(text, correct_answer)
            
            # Apply similarity filters
            if sim < self.min_similarity or sim > self.max_similarity:
                dtype = distractor_dict.get("type", "")
                # Allow numeric/formula errors even if similarity is low
                if dtype not in ["numeric_error", "formula_error"]:
                    continue
            
            # Add similarity score
            distractor_dict["_sim"] = sim
            cleaned.append(distractor_dict)

        if not cleaned:
            return []

        # Categorize distractors
        misconceptions = [d for d in cleaned if d.get("type") == "misconception"]
        similarities = [d for d in cleaned if d.get("type") == "similarity"]
        numerics = [d for d in cleaned if d.get("type") == "numeric_error"]
        formulas = [d for d in cleaned if d.get("type") == "formula_error"]
        
        # Unknown types (fall into default)
        others = [d for d in cleaned if d.get("type") not in ["misconception", "similarity", "numeric_error", "formula_error"]]

        # Rank based on question type
        ranked = []
        
        if question_type == "mathematical":
            # For math questions, prefer numeric errors first
            for d in numerics + formulas + misconceptions + similarities + others:
                if len(ranked) >= max_distractors:
                    break
                ranked.append(d)
        else:
            # For other types, prefer misconceptions first
            for d in misconceptions + similarities + formulas + numerics + others:
                if len(ranked) >= max_distractors:
                    break
                ranked.append(d)
        
        return ranked[:max_distractors]