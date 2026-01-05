from pydantic import BaseModel
from typing import List,Optional,Dict,Any


class TemplateConfig(BaseModel):
    template_stem:str
    variables:Dict[str,list[Any]]
    formula:Optional[str] =None

class QuestionMetadata(BaseModel):
    is_template:bool = False
    template_config:Optional[TemplateConfig] =None
    

class GenerationConfig(BaseModel):
    transformations:List[str]               #['paraphrase','scenerio']
    variants:int=1
    scenerio_domains: Optional[List[str]] =None
    generate_distractors:bool = False
    

class QpoolRequest(BaseModel):
    question_id: str
    base_stem: str
    base_answer:str
    difficulty : str
    concept_tags: List[str]
    
    questions_metadata: QuestionMetadata
    generation_config : GenerationConfig
    
    
class Variant(BaseModel):
    variant_stem: str 
    stem: str
    answer : str 
    distractors: Optional[List[str]] 
    lineage:Dict[str,Any]
    

class QpoolResponse(BaseModel):
    question_id: str 
    variants : List[Variant]   
    
    
    
     
        
    
        
            