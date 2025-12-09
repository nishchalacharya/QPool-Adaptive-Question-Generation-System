# agents/similarity_agent.py
import random
from typing import List, Dict, Optional
from utils import text_similarity
from .llm_interface import LLMClient

class SimilarityAgent:
    """Generates distractors with controlled semantic similarity."""
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client
        
        # Common modification patterns
        self.modification_patterns = [
            lambda s: s.replace("allows", "enables") if "allows" in s else None,
            lambda s: s.replace("helps", "assists in") if "helps" in s else None,
            lambda s: s.replace("prevents", "avoids") if "prevents" in s else None,
            lambda s: s.replace("improves", "enhances") if "improves" in s else None,
            lambda s: s.replace("better", "superior") if "better" in s else None,
            lambda s: s.replace("worse", "inferior") if "worse" in s else None,
            lambda s: s + " in most cases" if len(s) > 20 else None,
            lambda s: "Generally, " + s if not s.startswith("Generally") else None,
            lambda s: s.replace("is", "can be") if " is " in s else None,
            lambda s: s.replace("can", "may") if " can " in s else None,
        ]
    
    def _modify_with_patterns(self, text: str, n: int = 3) -> List[str]:
        """Modify text using patterns."""
        modified = []
        
        for pattern in self.modification_patterns:
            if len(modified) >= n:
                break
            
            try:
                result = pattern(text)
                if result and result != text:
                    modified.append(result)
            except Exception:
                continue
        
        return modified
    
    def _create_incomplete(self, text: str) -> List[str]:
        """Create incomplete versions."""
        sentences = text.split('. ')
        if len(sentences) > 1:
            # Remove last sentence
            incomplete = '. '.join(sentences[:-1]) + '.'
            return [incomplete]
        
        # Remove last clause if comma exists
        if ',' in text:
            parts = text.split(',')
            if len(parts) > 1:
                incomplete = ','.join(parts[:-1]) + '.'
                return [incomplete]
        
        return []
    
    def _adjust_similarity(self, text: str, correct: str, target_similarity: float = 0.6) -> str:
        """Adjust text to achieve target similarity."""
        current_sim = text_similarity(text, correct)
        
        if current_sim < target_similarity:
            # Make more similar by adding common phrases from correct answer
            words = set(correct.lower().split())
            text_words = set(text.lower().split())
            missing_words = words - text_words
            
            if missing_words:
                add_word = random.choice(list(missing_words))
                positions = ['start', 'middle', 'end']
                position = random.choice(positions)
                
                if position == 'start':
                    return f"{add_word.capitalize()} {text.lower()}"
                elif position == 'middle':
                    words_list = text.split()
                    if len(words_list) > 2:
                        insert_pos = len(words_list) // 2
                        words_list.insert(insert_pos, add_word)
                        return ' '.join(words_list)
                else:
                    return f"{text} {add_word}"
        
        return text
    
    def generate(self, correct_answer: str, n: int = 3, 
                 min_similarity: float = 0.4, max_similarity: float = 0.8) -> List[Dict]:
        """Generate similar distractors."""
        distractors = []
        
        # Method 1: Pattern-based modifications
        pattern_modified = self._modify_with_patterns(correct_answer, n=2)
        for text in pattern_modified:
            # Adjust similarity
            adjusted_text = self._adjust_similarity(text, correct_answer, 0.6)
            sim = text_similarity(adjusted_text, correct_answer)
            
            if min_similarity <= sim <= max_similarity:
                distractors.append({
                    "text": adjusted_text,
                    "type": "similarity",
                    "source": "pattern_modification",
                    "rationale": f"Modified with patterns (similarity: {sim:.2f})"
                })
        
        # Method 2: Incomplete versions
        incomplete_versions = self._create_incomplete(correct_answer)
        for text in incomplete_versions:
            sim = text_similarity(text, correct_answer)
            if min_similarity <= sim <= max_similarity:
                distractors.append({
                    "text": text,
                    "type": "similarity",
                    "source": "incomplete",
                    "rationale": f"Incomplete version (similarity: {sim:.2f})"
                })
        
        # Method 3: LLM paraphrases (if available)
        if self.llm_client and self.llm_client.is_available() and len(distractors) < n:
            llm_paraphrases = self.llm_client.generate_paraphrases(correct_answer, n=n-len(distractors))
            
            for text in llm_paraphrases:
                sim = text_similarity(text, correct_answer)
                if min_similarity <= sim <= max_similarity:
                    distractors.append({
                        "text": text,
                        "type": "similarity",
                        "source": "llm_paraphrase",
                        "rationale": f"LLM paraphrase (similarity: {sim:.2f})"
                    })
        
        # Method 4: Add/remove qualifiers
        if len(distractors) < n:
            qualifiers = ["Generally", "Typically", "Often", "Usually", "In most cases"]
            for qualifier in qualifiers[:2]:
                if not correct_answer.startswith(qualifier):
                    modified = f"{qualifier}, {correct_answer.lower()}"
                    sim = text_similarity(modified, correct_answer)
                    
                    if min_similarity <= sim <= max_similarity:
                        distractors.append({
                            "text": modified.capitalize(),
                            "type": "similarity",
                            "source": "qualifier_addition",
                            "rationale": f"Added qualifier (similarity: {sim:.2f})"
                        })
        
        # Remove duplicates and limit
        unique_texts = set()
        unique_distractors = []
        
        for d in distractors:
            if d["text"] not in unique_texts:
                unique_texts.add(d["text"])
                unique_distractors.append(d)
        
        return unique_distractors[:n]