# agents/misconception_agent.py
import random
from typing import List, Dict, Optional
from .llm_interface import LLMClient
from utils import load_json, save_json

class MisconceptionAgent:
    """Generates distractors from DB or LLM."""
    
    def __init__(self, db_path: str, llm_client: Optional[LLMClient] = None):
        self.db_path = db_path
        self.llm_client = llm_client
        self.misconceptions_db = self._load_database()
    
    def _load_database(self) -> Dict:
        """Load misconceptions database."""
        db = load_json(self.db_path)
        if not db:
            # Create initial structure
            db = {
                "architecture_basics": [
                    "A perceptron can solve XOR problems",
                    "MLPs are always better than single-layer networks for all tasks",
                    "More layers always mean better performance"
                ],
                "activation_functions": [
                    "Sigmoid is always better than ReLU for deep networks",
                    "ReLU cannot be used with gradient descent",
                    "Tanh activation prevents vanishing gradients completely"
                ],
                "parameters_calculation": [
                    "Parameters = input_units + output_units",
                    "Biases are not counted in parameter calculations",
                    "Parameters = (input_units + 1) * output_units"
                ]
            }
            save_json(db, self.db_path)
        return db
    
    def generate(self, concept_tag: str, correct_answer: str, n: int = 3) -> List[Dict]:
        """Generate misconception-based distractors."""
        distractors = []
        
        # 1. Get from database
        if concept_tag in self.misconceptions_db:
            misconceptions = self.misconceptions_db[concept_tag]
            random.shuffle(misconceptions)
            
            for mc in misconceptions[:min(n, len(misconceptions))]:
                distractors.append({
                    "text": mc,
                    "type": "misconception",
                    "source": "database",
                    "rationale": f"Common student misconception about {concept_tag}"
                })
        
        # 2. Generate from LLM if available and we need more
        if self.llm_client and self.llm_client.is_available() and len(distractors) < n:
            llm_misconceptions = self.llm_client.generate_misconceptions(
                concept_tag, correct_answer, n=n-len(distractors)
            )
            
            for mc in llm_misconceptions:
                distractors.append({
                    "text": mc,
                    "type": "misconception",
                    "source": "llm",
                    "rationale": f"LLM-generated misconception for {concept_tag}"
                })
                
                # Add to database for future use
                if concept_tag not in self.misconceptions_db:
                    self.misconceptions_db[concept_tag] = []
                if mc not in self.misconceptions_db[concept_tag]:
                    self.misconceptions_db[concept_tag].append(mc)
        
        # Save updated database
        save_json(self.misconceptions_db, self.db_path)
        
        return distractors[:n]