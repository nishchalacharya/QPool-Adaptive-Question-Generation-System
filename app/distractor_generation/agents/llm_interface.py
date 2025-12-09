# agents/llm_interface.py
import json
from typing import List
from config import Config

class LLMClient:
    """Groq LLM client for distractor generation."""
    
    def __init__(self, config: Config):
        self.config = config
        self.client = None
        
        if config.USE_LLM and config.GROQ_API_KEY:
            try:
                from groq import Groq
                self.client = Groq(api_key=config.GROQ_API_KEY)
                print(f"✅ Groq LLM client initialized with model: {config.GROQ_MODEL}")
            except ImportError:
                print("❌ groq package not installed. Install with: pip install groq")
            except Exception as e:
                print(f"❌ Error initializing Groq client: {e}")
        else:
            print("ℹ️  LLM disabled. Running in rule-based mode only.")
    
    def is_available(self) -> bool:
        return self.client is not None
    
    def _call_groq(self, prompt: str) -> str:
        """Call Groq API with error handling."""
        if not self.client:
            return ""
            
        try:
            response = self.client.chat.completions.create(
                model=self.config.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful teaching assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.config.LLM_TEMPERATURE,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ Groq API Error: {e}")
            return ""
    
    def generate_misconceptions(self, concept_tag: str, correct_answer: str, n: int = 3) -> List[str]:
        """Generate misconceptions using Groq."""
        if not self.is_available():
            return []
        
        prompt = f"""You are an expert in {concept_tag}. 

Correct statement: "{correct_answer}"

Generate {n} plausible misconceptions that students commonly have about this concept. 
Make them sound like reasonable but incorrect beliefs.

IMPORTANT: Return ONLY a JSON array of strings. Example:
["misconception 1", "misconception 2", "misconception 3"]"""

        try:
            response_text = self._call_groq(prompt)
            
            if not response_text:
                return []
            
            # Clean the response
            response_text = response_text.strip()
            
            # Try to parse as JSON
            try:
                result = json.loads(response_text)
                if isinstance(result, list):
                    return [str(item).strip() for item in result[:n]]
            except json.JSONDecodeError:
                # If not JSON, parse as text
                lines = [line.strip() for line in response_text.split('\n') if line.strip()]
                misconceptions = []
                
                for line in lines:
                    # Remove common prefixes
                    if line.startswith('"') and line.endswith('"'):
                        line = line[1:-1]
                    elif line.startswith("'"):
                        line = line[1:-1] if line.endswith("'") else line[1:]
                    elif line.startswith(('- ', '* ', '• ', '1. ', '2. ', '3. ')):
                        line = line[2:].strip()
                    
                    if line and len(line) > 10:  # Minimum length
                        misconceptions.append(line)
                
                return misconceptions[:n]
            
            return []
            
        except Exception as e:
            print(f"❌ Error generating misconceptions: {e}")
            return []
    
    def generate_paraphrases(self, text: str, n: int = 3) -> List[str]:
        """Generate paraphrases with slight errors using Groq."""
        if not self.is_available():
            return []
        
        prompt = f"""Paraphrase this sentence but introduce a subtle error in each paraphrase:

Original: "{text}"

Generate {n} paraphrases that are similar but contain a factual error or logical mistake.
Each should be a complete sentence.

IMPORTANT: Return ONLY a JSON array of strings. Example:
["paraphrase with error 1", "paraphrase with error 2", "paraphrase with error 3"]"""

        try:
            response_text = self._call_groq(prompt)
            
            if not response_text:
                return []
            
            # Clean the response
            response_text = response_text.strip()
            
            # Try to parse as JSON
            try:
                result = json.loads(response_text)
                if isinstance(result, list):
                    return [str(item).strip() for item in result[:n]]
            except json.JSONDecodeError:
                # If not JSON, parse as text
                lines = [line.strip() for line in response_text.split('\n') if line.strip()]
                paraphrases = []
                
                for line in lines:
                    # Remove common prefixes
                    if line.startswith('"') and line.endswith('"'):
                        line = line[1:-1]
                    elif line.startswith("'"):
                        line = line[1:-1] if line.endswith("'") else line[1:]
                    elif line.startswith(('- ', '* ', '• ', '1. ', '2. ', '3. ')):
                        line = line[2:].strip()
                    
                    if line and len(line) > 10 and text not in line:  # Avoid original
                        paraphrases.append(line)
                
                return paraphrases[:n]
            
            return []
            
        except Exception as e:
            print(f"❌ Error generating paraphrases: {e}")
            return []