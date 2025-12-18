# agents/numeric_agent.py
"""
SIMPLE: Takes a number, returns wrong numbers.
No formulas, no variables, no complexity.
"""

import random
from typing import List, Dict

import logging 
logging.basicConfig(level=logging.INFO)

class NumericAgent:
    def __init__(self):
        pass
    
    def generate(self, correct_answer: str, n: int = 4) -> List[Dict]:
        """
        SUPER SIMPLE: "35" → ["36", "34", "70", "17"]
        
        Args:
            correct_answer: String like "35", "2048", "12.5"
            n: How many wrong answers to generate
        """
        # Step 1: Convert string to number
        try:
            if '.' in correct_answer:
                value = float(correct_answer)
                is_integer = False
            else:
                value = int(correct_answer)
                is_integer = True
        except:
            # If not a number, return empty
            return []
        
        distractors = []
        
        # Step 2: Generate common wrong values
        if is_integer:
            # For integers
            common_errors = [
                value + 1,           # Off by +1
                max(0, value - 1),   # Off by -1  
                value * 2,           # Double
                value // 2 if value > 1 else 1,  # Half
                value + 10,          # Add 10
                max(0, value - 10),  # Subtract 10
                value * 10,          # Times 10
                value // 10 if value >= 10 else 1,  # Divide 10
            ]
        else:
            # For floats
            common_errors = [
                value + 0.1,         # Add small
                max(0, value - 0.1), # Subtract small
                value * 2,           # Double
                value / 2,           # Half
                value * 1.1,         # 10% more
                value * 0.9,         # 10% less
                value + 1,           # Add 1
                max(0, value - 1),   # Subtract 1
            ]
        
        # Step 3: Create distractor objects
        for wrong_value in common_errors:
            if len(distractors) >= n:
                break
            
            # Don't use the correct answer
            if wrong_value == value:
                continue
            
            # Format the number
            if is_integer:
                text = str(int(wrong_value))
            else:
                # Keep 2 decimal places
                text = f"{wrong_value:.2f}"
            
            distractors.append({
                "text": text,
                "type": "numeric_error",
                "source": "numeric_variation",
                "rationale": f"Modified from {value}"
            })
            logging.info(f"Generated numeric distractor: {text}")
        
        return distractors[:n]