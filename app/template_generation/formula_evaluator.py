# src/formula_evaluator.py
from sympy import sympify


import logging
logger=logging.getLogger(__name__) 


# def evaluate_Formula(expr_str: str):
#     """Safely evaluate a mathematical formula string. Returns float if numeric, string if symbolic, None if invalid."""
#     if not expr_str:
#         logger.info("No formula provided (None/empty)")
#         return None
    
#     try:
#         logger.info(f"Evaluating formula: {expr_str}")
#         expr = sympify(expr_str)
        
#         # Try to convert to float if fully numeric
#         try:
#             result = float(expr)
#             logger.info(f"Formula evaluated to numeric: {result}")
#             return result
#         except (TypeError, ValueError):
#             # It's a symbolic expression (like 4*x)
#             result = str(expr)
#             logger.info(f"Formula evaluated to symbolic: {result}")
#             return result
            
#     except Exception as e:
#         logger.warning(f"Error evaluating formula: {expr_str} → {e}")
#         return None   # this use  



# -----------------------------------------------
def evaluate_Formula(expr_str: str):
    """Safely evaluate a mathematical formula string."""
    if not expr_str:
        logger.info("No formula provided (None/empty)")
        return None
    
    try:
        logger.info(f"Evaluating formula: {expr_str}")
        expr = sympify(expr_str.replace("^", "**"))
        
        # Try to convert to float if fully numeric
        try:
            result = float(expr)
            logger.info(f"Formula evaluated to numeric: {result}")
            return result
        except (TypeError, ValueError):
            # It's a symbolic expression
            # NORMALIZE FORMAT: Remove unnecessary * for cleaner output
            result = str(expr).replace("**", "^")  # Keep ^ for power
            
            # Remove * between numbers and variables (4*x → 4x)
            import re
            result = re.sub(r'(\d+)\*([a-zA-Z])', r'\1\2', result)  # 4*x → 4x
            result = re.sub(r'([a-zA-Z])\*(\d+)', r'\1\2', result)  # x*4 → x4
            result = re.sub(r'([a-zA-Z])\*([a-zA-Z])', r'\1\2', result)  # x*y → xy
            
            logger.info(f"Formula evaluated to symbolic (normalized): {result}")
            return result
            
    except Exception as e:
        logger.warning(f"Error evaluating formula: {expr_str} → {e}")
        return expr_str  # Return original as fallback


#-------------------------------------------------------

 


# from sympy import sympify

# def evaluate_Formula(expr_str: str, variables: dict) -> float:
#     """Safely evaluate a mathematical formula string with variables."""
#     logger.info(f"Evaluating formula: {expr_str} with vars {variables}")
#     if not expr_str:
#         logger.info("Expr_str not found/None")
#         return None
#     try:
#         expr_str = expr_str.replace("^", "**")  # normalize power
#         expr = sympify(expr_str)
#         logger.info(f"Formula evaluated to {expr}")
#         return float(expr.subs(variables))
#     except Exception as e:
#         # print(f"Error evaluating formula: {expr_str} → {e}")
#         logger.exception("Formula evaluation failed")
#         return None
