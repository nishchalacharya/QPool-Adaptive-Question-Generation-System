import re 
import random 
from typing import List,Dict


class LogicFlipAgent:
    """Flips logic in statements to create distractors."""
    
    def __init__(self):
        self.words_flip = {
            "is": "is not",
            "is not": "is",
            "can": "cannot",
            "cannot": "can",
            "does": "does not",
            "does not": "does",
            "has": "does not have",
            "have": "do not have",
            "will": "will not",
            "will not": "will",
            "should": "should not",
            "should not": "should",
            "must": "must not",
            "must not": "must",
            "helps": "hinders",
            "hinders": "helps",
            "prevents": "causes",
            "causes": "prevents",
            "mitigates": "exacerbates",
            "exacerbates": "mitigates",
            "increases": "decreases",
            "decreases": "increases",
            "improves": "worsens",
            "worsens": "improves",
            "better": "worse",
            "worse": "better",
            "higher": "lower",
            "lower": "higher",
            "more": "less",
            "less": "more",
            "always": "never",
            "never": "always",
            "all": "none",
            "none": "all",
            "only": "not only",
            "requires": "does not require"    
        }
        
    # Phrase-level flips
        self.phrase_flips = [
            ("because of", "despite"),
            ("due to", "regardless of"),
            ("in order to", "but cannot"),
            ("allows for", "prevents"),
            ("enables", "disables"),
            ("supports", "opposes"),
            ("facilitates", "complicates"),
            ("single-layer", "multi-layer"),
            ("multi-layer", "single-layer"),
            ("linearly separable", "non-linearly separable"),
            ("non-linear", "linear")
        ]
    # comparative flips 
        self.comparative_flips = [
            ("preferred over", "not preferred to"),
            ("better than", "worse than"),
            ("more efficient than", "less efficient than"),
            ("faster than", "slower than"),
            ("simpler than", "more complex than")
        ] 
        
    def _flip_words(self,text:str)->List[str]:
        """Flip individual words in the text."""
        flipped =[]
        words =text.lower().split()
        
        # Try flipping each word that has a flip rule   
        for i,word in enumerate(words):
            if word in self.words_flip:
                new_words = words.copy()
                new_words[i] =self.words_flip[word]
                flipped_text = ' '.join(new_words)
                flipped.append(flipped_text.capitalize())
        return flipped
            
            
    def _flip_phrases(self,text:str)->List[str]:
        """Flip phrases in the text."""  
        flipped =[]
        lower_text =text.lower()
        
        #Flip phrases 
        for phrase,replacement in self.phrase_flips:
            if phrase in lower_text:
                flipped_text = lower_text.replace(phrase,replacement)
                flipped.append(flipped_text.capitalize())
                
        # Flip comparatives        
        for comp, replacement in self.comparative_flips:    
            if comp in lower_text:
                flipped_text = lower_text.replace(comp, replacement)
                flipped.append(flipped_text.capitalize())  
                
            return flipped 
     
    def _negate_statement(self,text:str)-> str :
        """Add "It is not true that" to negate the whole statement."""
        return f"It is not true that {text.lower()}".capitalize() 
    
    def generate(self, correct_answer: str, n: int = 3) -> List[Dict]:
        """Generate logic-flipped distractors."""
        distractors = []
        
        # Method 1: Flip individual words
        word_flipped = self._flip_words(correct_answer)
        for text in word_flipped[:2]:  # Take max 2
            distractors.append({
                "text": text,
                "type": "logic_flip",
                "source": "word_flip",
                "rationale": "Flipped key word to opposite meaning"
            })     
            
        # Method 2: Flip phrases
        phrase_flipped = self._flip_phrases(correct_answer)
        for text in phrase_flipped[:2]:
            distractors.append({
                "text": text,
                "type": "logic_flip",
                "source": "phrase_flip",
                "rationale": "Flipped phrase to opposite meaning"
            })  
            
        # Method 3: Full negation
        if len(distractors) < n:
            distractors.append({
                "text": self._negate_statement(correct_answer),
                "type": "logic_flip",
                "source": "full_negation",
                "rationale": "Negated entire statement"
            })    
            
        # Remove exact duplicates and limit
        unique_texts = set()
        unique_distractors = []
        
        for d in distractors:
            if d["text"] not in unique_texts:
                unique_texts.add(d["text"])
                unique_distractors.append(d)
        
        return unique_distractors[:n]    
                      
                 
        