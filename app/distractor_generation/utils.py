# utils.py
import json
import difflib
import random
import re
from typing import List, Dict, Any, Optional
from jinja2 import Template

def load_json(filepath: str) -> Dict:
    """Load JSON file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print(f"Error: {filepath} is not valid JSON")
        return {}

def save_json(data: Dict, filepath: str) -> None:
    """Save data to JSON file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def text_similarity(text1: str, text2: str) -> float:
    """Calculate text similarity (0 to 1)."""
    return difflib.SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

def remove_duplicates(items: List[Dict]) -> List[Dict]:
    """Remove duplicate items while preserving order."""
    seen = set()
    result = []
    for item in items:
        text = item.get('text', '').lower().strip()
        if text and text not in seen:
            seen.add(text)
            result.append(item)
    return result









# def fill_template(template: str, variables: Dict) -> str:
#     """Fill template with variables using Jinja2."""
#     try:
#         jinja_template = Template(template)
#         return jinja_template.render(**variables)
#     except Exception as e:
#         print(f"Template error: {e}")
#         return template

# def select_random_variables(variables: Dict) -> Dict:
#     """Select random values from variable lists."""
#     result = {}
#     for key, values in variables.items():
#         if isinstance(values, list) and values:
#             result[key] = random.choice(values)
#         else:
#             result[key] = values
#     return result

# def evaluate_formula(formula: str, variables: Dict) -> Any:
#     """Evaluate a formula with variables."""
#     try:
#         # Safe evaluation - only basic math
#         locals_dict = {}
#         for k, v in variables.items():
#             locals_dict[k] = v
        
#         # Create safe expression
#         expr = formula
#         for k, v in variables.items():
#             expr = expr.replace(f"{{{{{k}}}}}", str(v))
        
#         # Use eval with limited builtins
#         allowed_names = {'__builtins__': None}
#         allowed_names.update(locals_dict)
        
#         result = eval(expr, {"__builtins__": None}, allowed_names)
#         return result
#     except Exception as e:
#         print(f"Formula evaluation error: {e}")
#         return None