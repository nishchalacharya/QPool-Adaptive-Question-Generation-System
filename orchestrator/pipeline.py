import uuid 
import logging

logger=logging.getLogger(__name__)

class QpoolPipeline:
    def __init__(self,template,scenerio,paraphrase,distractor):
        self.template= template
        self.scenerio =scenerio
        self.paraphrase = paraphrase
        self.distractor = distractor
        
    
    def run(self,req):
        logger.info("Pipeline started")
        logger.info(f"Transformations: {req.generation_config.transformations}")
        questions=[]
        
        #TEMPLATE 
        if req.questions_metadata.is_template:
            logger.info("Routing to TEMPLATE generator")
            questions=self.template.generate(
                req.questions_metadata.template_config
            )
        else:
            questions=[{
                "stem":req.base_stem,
                "answer":req.base_answer,
                "lineage":{"source":"base"}     
            }]        
            
        # SCENERIO:
        if "scenario" in req.generation_config.transformations:
            logger.info("Routing to SCENERIO generator")
            questions=self.scenerio.apply(
                questions,
                req.generation_config.scenerio_domains
            )
        # PARAPHRASE:
        if "paraphrase" in req.generation_config.transformations:
            logger.info("Routing to PARAPHRASE generator")
            questions=self.paraphrase.apply(
                questions,
                req.generation_config.variants,
                req.difficulty
            )    
        # DISTRACTORS :
        if req.generation_config.generate_distractors:
            logger.info("Routing to DISTRACTOR generator")
            
                
                    
                
            for q in questions:
                if not q.get("answer"):
                    logger.warning(
                        "Skipping distractors:answer missing"
                    )
                    continue
                q["distractors"]=self.distractor.generate(
                        q["stem"],
                        q["answer"],
                        req.difficulty,
                        req.concept_tags
                    )  
        # attach IDs
        for q in questions:
            q["variant_id"]=str(uuid.uuid4())
        
        return questions              