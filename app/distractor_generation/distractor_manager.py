# distractor_manager.py
from typing import List, Dict, Optional
import random
from config import Config
from agents.misconception_agent import MisconceptionAgent
from agents.logic_agent import LogicFlipAgent
from agents.numeric_agent import NumericAgent
from agents.similarity_agent import SimilarityAgent
from agents.validator import Validator
from agents.llm_interface import LLMClient
from utils import fill_template, select_random_variables

class DistractorManager:
    """Main orchestrator for distractor generation."""
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        
        # Initialize LLM client
        self.llm_client = LLMClient(self.config) if self.config.USE_LLM else None
        
        # Initialize agents
        self.misconception_agent = MisconceptionAgent(
            self.config.MISCONCEPTIONS_DB_PATH,
            self.llm_client
        ) if self.config.ENABLE_MISCONCEPTION_AGENT else None
        
        self.logic_agent = LogicFlipAgent() if self.config.ENABLE_LOGIC_AGENT else None
        self.numeric_agent = NumericAgent() if self.config.ENABLE_NUMERIC_AGENT else None
        self.similarity_agent = SimilarityAgent(self.llm_client) if self.config.ENABLE_SIMILARITY_AGENT else None
        
        # Initialize validator
        self.validator = Validator(
            min_similarity=self.config.MIN_SIMILARITY,
            max_similarity=self.config.MAX_SIMILARITY
        )
    
    def _get_correct_answer(self, question: Dict) -> str:
        """Extract correct answer from question."""
        if "answer" in question:
            return question["answer"]
        elif "answer_formula" in question and "variables" in question:
            # Fill template with random variables
            formula = question["answer_formula"]
            variables = select_random_variables(question["variables"])
            return str(fill_template(formula, variables))
        return ""
    
    def _select_variables(self, question: Dict) -> Dict:
        """Select variables for template filling."""
        if "variables" in question:
            return select_random_variables(question["variables"])
        return {}
    
    def generate_distractors(self, question: Dict) -> List[Dict]:
        """Generate distractors for a question."""
        all_distractors = []
        
        # Get correct answer
        correct_answer = self._get_correct_answer(question)
        if not correct_answer:
            return []
        
        # Get concept tag
        concept_tag = question.get("concept_tag", "")
        question_type = question.get("type", "").lower()
        
        print(f"\nProcessing {question['core_id']} ({question_type}, {concept_tag})")
        
        # 1. Misconception Agent (for all question types)
        if self.misconception_agent and concept_tag:
            misconceptions = self.misconception_agent.generate(
                concept_tag, correct_answer, n=3
            )
            all_distractors.extend(misconceptions)
            print(f"  ✓ Misconceptions: {len(misconceptions)} generated")
        
        # 2. Logic Agent (for theoretical/conceptual questions)
        if self.logic_agent and question_type in ["theoretical", "conceptual"]:
            logic_distractors = self.logic_agent.generate(correct_answer, n=2)
            all_distractors.extend(logic_distractors)
            print(f"  ✓ Logic flips: {len(logic_distractors)} generated")
        
        # 3. Numeric Agent (for mathematical questions)
        if self.numeric_agent and question_type == "mathematical":
            numeric_distractors = self.numeric_agent.generate(correct_answer, n=3)
            all_distractors.extend(numeric_distractors)
            print(f"  ✓ Numeric errors: {len(numeric_distractors)} generated")
        
        # 4. Similarity Agent (for all except mathematical)
        if self.similarity_agent and question_type != "mathematical":
            similarity_distractors = self.similarity_agent.generate(
                correct_answer, 
                n=2,
                min_similarity=self.config.MIN_SIMILARITY,
                max_similarity=self.config.MAX_SIMILARITY
            )
            all_distractors.extend(similarity_distractors)
            print(f"  ✓ Similarity: {len(similarity_distractors)} generated")
        
        # 5. Validate and rank
        if all_distractors:
            print(f"  Total candidates: {len(all_distractors)}")
            final_distractors = self.validator.filter_and_rank(
                all_distractors, 
                correct_answer,
                max_distractors=self.config.MAX_DISTRACTORS
            )
            print(f"  Final selection: {len(final_distractors)} distractors")
            return final_distractors
        
        return []