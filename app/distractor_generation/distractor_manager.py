# distractor_manager.py
import re
from typing import List, Dict
from config import Config
from agents.numeric_agent import NumericAgent
from agents.llm_agent import LLMAgent
from agents.hybrid_agent import HybridAgent
from utils import text_similarity
import logging

logging.basicConfig(level=logging.INFO)

class DistractorManager:
    """Main manager for distractor generation."""
    
    def __init__(self, config: Config):
        self.config = config
        self.numeric_agent = NumericAgent()
        self.llm_agent = LLMAgent(config) if config.USE_LLM else None
        
        # Initialize hybrid agent with LLM agent
        if config.USE_LLM and config.AGENT_TYPE == "hybrid":
            self.hybrid_agent = HybridAgent(config, self.llm_agent)
            logging.info("Hybrid agent initialized with LLM agent.")
        else:
            self.hybrid_agent = None
            logging.info("Hybrid agent not initialized.")
            
    
    def generate_distractors(self, question: Dict) -> List[Dict]:
        """Generate distractors based on agent type."""
        answer = question["answer"]
        q_type = question["type"]
        concept_tag = question.get("concept_tag", "")
        
        # Numeric questions use numeric agent
        if q_type == "mathematical" and self._is_purely_numeric(answer):
            logging.info("Using Numeric Agent for purely numeric answer.")
            distractors = self.numeric_agent.generate(answer)
            logging.info(f"Numeric agent generated {len(distractors)} distractors.")
            return self._filter_distractors(distractors, answer)
        
        # Choose agent based on configuration
        if self.config.AGENT_TYPE == "llm" and self.llm_agent:
            distractors = self.llm_agent.generate(
                stem=question["stem"],
                answer=answer,
                q_type=q_type,
                concept_tag=concept_tag
            )
            logging.info(f"LLM agent generated {len(distractors)} distractors.")
        
        elif self.config.AGENT_TYPE == "hybrid" and self.hybrid_agent:
            distractors = self.hybrid_agent.generate(
                stem=question["stem"],
                answer=answer,
                q_type=q_type,
                concept_tag=concept_tag
            )
            logging.info(f"Hybrid agent generated {len(distractors)} distractors.")
        
        else:
            # Fallback (shouldn't reach here for configured system)
            distractors = []
        
        filtered = self._filter_distractors(distractors, answer)
        return filtered[:self.config.MAX_DISTRACTORS_PER_QUESTION]
    
    # Rest of the methods remain the same...
    def _is_purely_numeric(self, answer: str) -> bool:
        """Check if answer is purely numeric."""
        patterns = [
            r'^[0-9]+$',                    # 7, 120
            r'^[0-9]+\.[0-9]+$',           # 3.14, 0.5
            r'^[0-9]+/[0-9]+$',            # 3/4, 1/2
            r'^[0-9]+π$',                  # 25π
            r'^π$',                        # π
            r'^e$',                        # e
        ]
        
        answer = answer.strip().lower()
        for pattern in patterns:
            if re.match(pattern, answer):
                return True
        return False
    
    def _filter_distractors(self, distractors: List[Dict], correct_answer: str) -> List[Dict]:
        """Filter and validate distractors."""
        valid = []
        seen = set()
        
        for d in distractors:
            if not isinstance(d, dict):
                continue
                
            text = d.get("text", "")
            if not isinstance(text, str):
                continue
                
            text = text.strip()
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
            
            # Calculate similarity
            similarity = text_similarity(text, correct_answer)
            
            # Apply similarity filters
            if similarity < self.config.MIN_SIMILARITY:
                continue
            if similarity > self.config.MAX_SIMILARITY and d.get("type") != "numeric":
                continue
            
            # Ensure all required fields
            d["text"] = text
            d["_sim"] = similarity
            
            if "type" not in d:
                d["type"] = "generated"
            if "source" not in d:
                d["source"] = "unknown"
            if "rationale" not in d:
                d["rationale"] = "Generated distractor"
            
            valid.append(d)
        
        # Sort by similarity (medium similarity is best)
        valid.sort(key=lambda x: abs(x["_sim"] - 0.5))
        
        return valid