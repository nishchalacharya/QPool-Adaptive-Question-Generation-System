from qpool.app.distractor_generation.distractor_manager import DistractorManager
from qpool.config import Config



# class DistractorAdapter:
#     def generate(self,stem,answer,difficulty,concept_tags):
#         config=Config()
#         return  DistractorManager(config).generate_distractors(
#             question=stem,
#             answer=answer,
#             difficulty=difficulty,
#             concept_tag=concept_tags  
#         )



# from qpool.app.distractor_generation.distractor_manager import DistractorManager
# from qpool.config import Config

class DistractorAdapter:
    def generate(self, stem, answer, difficulty, concept_tags):
        # Create config
        config = Config()
        
        # Create question dict matching DistractorManager's expected format
        question_dict = {
            "stem": stem,
            "answer": str(answer),
            "type": "mathematical" if self._is_numeric(answer) else "conceptual",
            "concept_tag": concept_tags[0] if concept_tags else "",
        }
        
        # Get distractors
        manager = DistractorManager(config)
        distractor_dicts = manager.generate_distractors(question_dict)
        
        # Extract just the text values
        distractors = []
        for d in distractor_dicts:
            if isinstance(d, dict) and "text" in d:
                distractors.append(d["text"])
            elif isinstance(d, str):
                distractors.append(d)
            else:
                distractors.append(str(d))
        
        return distractors
    
    def _is_numeric(self, value):
        """Check if value is numeric."""
        try:
            float(str(value))
            return True
        except (ValueError, TypeError):
            return False
    