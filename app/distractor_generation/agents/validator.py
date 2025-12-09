# agents/validator.py
from typing import List, Dict
from utils import text_similarity, remove_duplicates

class Validator:
    """Validates and ranks distractors for ALL question types."""
    
    def __init__(self, min_similarity: float = 0.1, max_similarity: float = 0.95,
                 min_length: int = 5, max_length: int = 500):
        self.min_similarity = min_similarity
        self.max_similarity = max_similarity
        self.min_length = min_length
        self.max_length = max_length
    
    def filter_and_rank(self, distractors: List[Dict], correct_answer: str, 
                       max_distractors: int = 4) -> List[Dict]:
        """
        General validator that works for ALL question types.
        
        Strategy:
        1. Filter out invalid distractors (duplicates, too short, etc.)
        2. For mathematical questions (detected by numeric answers): prioritize numeric errors
        3. For conceptual questions: ensure type diversity
        4. Always keep the best distractors
        """
        if not distractors:
            return []
        
        # Step 1: Remove duplicates
        unique_distractors = remove_duplicates(distractors)
        
        # Step 2: Basic filtering - check all distractors
        valid_distractors = []
        for d in unique_distractors:
            text = d.get("text", "").strip()
            dtype = d.get("type", "")
            
            # Skip empty
            if not text:
                continue
            
            # Skip if same as correct answer
            if text.lower() == correct_answer.lower():
                continue
            
            # Length check with different rules for different types
            if dtype == "numeric_error":
                # Numbers can be short: "2049" = 4 chars
                if len(text) < 1:
                    continue
            else:
                # Text answers should be meaningful: minimum 10 chars
                if len(text) < 10:
                    continue
            
            # Check if answer looks numeric (for math question detection)
            is_numeric_answer = self._looks_like_number(correct_answer)
            
            # For numeric answers, be lenient with similarity for numeric errors
            if dtype == "numeric_error" and is_numeric_answer:
                # Numbers like "2049" vs "2048" have low text similarity
                # But that's OK for math questions
                pass
            else:
                # For text answers, check similarity
                similarity = text_similarity(text, correct_answer)
                if similarity < self.min_similarity or similarity > self.max_similarity:
                    continue
            
            valid_distractors.append(d)
        
        # Step 3: If we have fewer than needed, return them
        if len(valid_distractors) <= max_distractors:
            return valid_distractors[:max_distractors]
        
        # Step 4: Smart ranking based on answer type
        return self._smart_ranking(valid_distractors, correct_answer, max_distractors)
    
    def _smart_ranking(self, distractors: List[Dict], correct_answer: str, 
                      max_distractors: int) -> List[Dict]:
        """Smart ranking that adapts to question type."""
        
        # Detect if this is likely a mathematical question
        is_mathematical = self._looks_like_number(correct_answer)
        
        # Categorize distractors
        numeric_errors = [d for d in distractors if d.get("type") == "numeric_error"]
        misconceptions = [d for d in distractors if d.get("type") == "misconception"]
        logic_flips = [d for d in distractors if d.get("type") == "logic_flip"]
        similarities = [d for d in distractors if d.get("type") == "similarity"]
        others = [d for d in distractors if d.get("type") not in 
                 ["numeric_error", "misconception", "logic_flip", "similarity"]]
        
        ranked = []
        
        if is_mathematical and numeric_errors:
            # MATHEMATICAL QUESTION STRATEGY:
            # 1. Prioritize numeric errors (students make calculation mistakes)
            # 2. Add 1-2 misconceptions if available
            # 3. Don't use logic/similarity for math questions
            
            # Take 3-4 numeric errors
            for num_err in numeric_errors[:4]:
                if len(ranked) >= max_distractors:
                    break
                ranked.append(num_err)
            
            # Add misconceptions if we have space
            for mc in misconceptions:
                if len(ranked) >= max_distractors:
                    break
                ranked.append(mc)
                
        else:
            # CONCEPTUAL/THEORETICAL QUESTION STRATEGY:
            # 1. Ensure type diversity (1 of each type if possible)
            # 2. Prefer misconceptions (real student errors)
            # 3. Mix logic flips and similarities
            
            # Try to get one of each type for diversity
            type_slots = {
                "misconception": misconceptions,
                "logic_flip": logic_flips,
                "similarity": similarities,
                "numeric_error": numeric_errors,  # Rare for conceptual
                "other": others
            }
            
            # First pass: take one of each available type
            for dtype, slot_list in type_slots.items():
                if slot_list and len(ranked) < max_distractors:
                    ranked.append(slot_list[0])
            
            # If still have space, fill with remaining best distractors
            # Prefer misconceptions > logic > similarity > others
            priority_order = [
                ("misconception", misconceptions),
                ("logic_flip", logic_flips),
                ("similarity", similarities),
                ("numeric_error", numeric_errors),
                ("other", others)
            ]
            
            for dtype, slot_list in priority_order:
                for d in slot_list:
                    if len(ranked) >= max_distractors:
                        break
                    if d not in ranked:
                        ranked.append(d)
        
        # Ensure we don't exceed max
        return ranked[:max_distractors]
    
    def _looks_like_number(self, text: str) -> bool:
        """Check if text looks like a number."""
        if not text:
            return False
        
        cleaned = text.strip()
        
        # Common number patterns
        if cleaned.isdigit():  # "2048"
            return True
        
        # Float patterns: "12.5", "0.001"
        if cleaned.replace('.', '', 1).isdigit() and cleaned.count('.') <= 1:
            return True
        
        # Scientific notation: "1e-3"
        if 'e' in cleaned.lower():
            parts = cleaned.lower().split('e')
            if len(parts) == 2:
                if parts[0].replace('.', '', 1).isdigit() and parts[1].replace('-', '', 1).isdigit():
                    return True
        
        return False