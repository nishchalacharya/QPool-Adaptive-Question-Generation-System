import logging 
from qpool.app.template_generation.combinator import generate_combinations_of_data
from qpool.app.template_generation.template_engine import render_template
from qpool.app.template_generation.formula_evaluator import evaluate_Formula

logger = logging.getLogger(__name__)

class TemplateAdapter:
    def generate(self, config):
        if not config.formula:
            raise ValueError(
                "Template based generation requires a formula"
                "Use paraphrase or scenerio for non mathematical questions"
            )
        output = []
        logger.info("TemplateAdapter.generate() entered")
        combos = generate_combinations_of_data(config.variables)
        logger.info(f"Generated {len(combos)} variable combinations")
        
        for c in combos:
            stem = render_template(config.template_stem, c)
            logger.info(f"Rendered stem: {stem}")
            
            # Render formula template with variables, then evaluate
            rendered_formula = render_template(config.formula, c)
            logger.info(f"Rendered formula: {rendered_formula}")
            
            answer = evaluate_Formula(rendered_formula)
            logger.info(f"Formula output: {answer}")
            
            output.append({
                "stem": stem,
                "answer": answer,
                "lineage": {"template_vars": c}  
            })
        return output