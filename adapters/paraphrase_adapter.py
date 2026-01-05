from qpool.app.paraphasing.paraphasing_engine import generate_paraphrases_groq,generate_paraphrases_gemini
from qpool.app.paraphasing.paraphase_utils import map_difficulty_to_complexity
import logging 

logger =logging.getLogger(__name__)


class ParaphraseAdapter:
    def apply(self,questions,n,difficulty):
        logger.info("Paraphrase  Adapter called")
        output=[]
        complexity=map_difficulty_to_complexity(difficulty)
        
        for q in questions:
            paras=generate_paraphrases_groq(
                q["stem"],
                n_variants=n,
                complexity=complexity
            )
            for p in paras:
                output.append({
                    "stem":p,
                    "answer":q["answer"],
                    "lineage":{**q["lineage"],"paraphrase":True}     
                })
        return output 
            
        