import logging
import json
from fastapi import APIRouter
from qpool.schemas.qpool_schema import QpoolRequest,QpoolResponse
from qpool.orchestrator.pipeline import QpoolPipeline
from qpool.adapters import (
    template_adapter,
    scenerio_adapter,
    paraphrase_adapter,
    distractor_adapter  
)

logger=logging.getLogger(__name__)

router=APIRouter()

pipeline = QpoolPipeline(
    template_adapter.TemplateAdapter(),
    scenerio_adapter.ScenerioAdapter(),
    paraphrase_adapter.ParaphraseAdapter(),
    distractor_adapter.DistractorAdapter()
)

@router.post("/generate")
def generate_questions(req:QpoolRequest):
    logger.info("API HIT: /qpool/generate")
    logger.info(f"Request received: {req.model_dump()}")
    # print(f"Received request: {json.dumps(req.dict(), indent=2)}")
    try:
        variants= pipeline.run(req)
        
        # Ensure response matches the expected schema
        response_variants = []
        for v in (variants if variants else []):
            response_variants.append({
                "variant_stem": v.get("stem", "") if isinstance(v, dict) else "",
                "stem": v.get("stem", "") if isinstance(v, dict) else "",
                "answer": v.get("answer", "") if isinstance(v, dict) else "",
                "distractors": v.get("distractors", []) if isinstance(v, dict) else [],
                "lineage": v.get("lineage", {}) if isinstance(v, dict) else {}
            })
        logger.info(f"Pipeline success. Variants count: {len(response_variants)}")    
        
        return {
            "question_id": req.question_id,
            "variants": response_variants  
        }
    except Exception as e:
        import traceback
        logger.exception("API failed during generation")
        # print(traceback.format_exc())
        return {
            "question_id": req.question_id,
            "variants": [{
                "variant_stem": req.base_stem,
                "stem": req.base_stem,
                "answer": req.base_answer,
                "distractors": [],
                "lineage": {"error": str(e), "type": type(e).__name__}
            }]
        }
    

