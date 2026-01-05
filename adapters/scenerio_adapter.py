from qpool.app.scenerio_generation.scenerio_engine import generate_scenerio_based_question
import logging 
from qpool.core import logging_config

logger=logging.getLogger(__name__)

class ScenerioAdapter:
    def apply(self, questions, domains):
        logger.info("Scenerio Adapter called")
        output=[]
        for q in questions:
            for d in domains:
                # generate_scenerio_based_question returns a LIST of scenario questions
                scenario_questions = generate_scenerio_based_question(
                    q["stem"],
                    d
                )
                
                # Create a separate variant for each scenario
                if isinstance(scenario_questions, list):
                    for scenario_stem in scenario_questions:
                        output.append({
                            "stem": scenario_stem,
                            "answer": q["answer"],
                            "lineage": {**q["lineage"], "scenerio": d}
                        })
                else:
                    # Fallback if it returns a single string
                    output.append({
                        "stem": scenario_questions,
                        "answer": q["answer"],
                        "lineage": {**q["lineage"], "scenerio": d}
                    })
        return output
            
        

