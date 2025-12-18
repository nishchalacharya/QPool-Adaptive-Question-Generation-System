# agents/core_agent.py
import logging
from typing import Dict
logging.basicConfig(level=logging.INFO)


class CoreAgent:
    def analyze(self, question: Dict) -> Dict:
        stem = question.get("stem", "") or ""
        answer = question.get("answer", "") or ""

        def is_number(s: str):
            s = s.strip()
            try:
                float(s)
                return True
            except:
                return False

        is_numeric = is_number(answer)
        formula_indicators = ['=', '+', '-', '/', '*', '^', 'ψ', 'ħ', 'd/', '∑', '∫']
        is_formula = any(sym in answer for sym in formula_indicators)
        is_fill = ('____' in stem) or ('blank' in stem.lower())
        code_indicators = ['def ', 'function', '{', '}', ';', '->', 'printf', 'console.log']
        is_code = any(c in stem for c in code_indicators) or any(c in answer for c in code_indicators)
        is_long_text = len(answer.split()) > 6 and not is_formula and not is_numeric and not is_code

        if is_numeric:
            detected_type = "mathematical"
        elif is_formula:
            detected_type = "formula"
        elif is_code:
            detected_type = "code"
        elif is_fill:
            detected_type = "fill_blank"
        elif is_long_text:
            detected_type = "conceptual"
        else:
            detected_type = "short_text"
        
        logging.info(f"Question analysis: detected_type={detected_type}, is_numeric={is_numeric}, is_formula={is_formula}, is_code={is_code}, is_fill={is_fill}, is_long_text={is_long_text}")    

        return {
            "detected_type": detected_type,
            "is_numeric": is_numeric,
            "is_formula": is_formula,
            "is_code": is_code,
            "is_fill": is_fill,
            "is_long_text": is_long_text
        }
