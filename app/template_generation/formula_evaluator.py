# src/formula_evaluator.py
from sympy import sympify

def evaluate_Formula(expr_str: str) -> float:
    """Safely evaluate a mathematical formula string."""
    try:
        return float(sympify(expr_str))
    except Exception as e:
        print(f"Error evaluating formula: {expr_str} → {e}")
        return None
