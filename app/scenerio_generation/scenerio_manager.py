import json 
import time
from scenerio_engine import generate_scenerio_based_question


def load_core_questions(path):
    with open(path,"r",encoding="utf-8") as f :
        return json.load(f)
    

def save_scenerio_questions(output_path,data):
    with open(output_path,"w",encoding="utf-8") as f:
        json.dump(data,f,indent=2,ensure_ascii=False)
        

def generate_scenerio_for_all_questions(core_path,output_path,n_variants=5):
    core_questions=load_core_questions(core_path)[20:30]
    scenerio_all_questions=[]
    
    print(f"Starting scenerio generation for {len(core_questions)}questions...")
    
    for i,q in enumerate(core_questions):
        print(f"Processing {i+1}/{len(core_questions)}: {q['core_id']}")
        scenerio_questions=generate_scenerio_based_question(q['original_stem'],['hopsital','education','finance'],complexity='moderate',n_variants=n_variants)
        result={
            "core_id":q.get('core_id'),
            "original_stem":q['original_stem'],
            "original_answer":q.get('original_answer',q.get('answer_formula','')),
            "variables":q.get('variables',{}),
            "scenerio_based_questions":scenerio_questions,
            "difficulty":q.get('difficulty','medium'),
            'type':q['type']       
            
        }
        scenerio_all_questions.append(result)
        time.sleep(2)
    save_scenerio_questions(output_path,scenerio_all_questions)
    print(f" Done! Saved {len(scenerio_all_questions)} questions to {output_path}")
    
    
    
if __name__ == "__main__":
    
    generate_scenerio_for_all_questions(
        core_path="../../data/scraped_data/final1_questions_data.json", #input path for core questions to generate scenerios based questions
        output_path="../../outputs/scraped_data_ans1.json", # output path for paraphrased questions 
        n_variants=5
    )    
        
        
        
        
    

    
            
            
    