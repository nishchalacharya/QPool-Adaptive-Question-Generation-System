from qvariant_engine import generate_qvariant_unfamiliar_context
import logging
import time
import json
from engine import  generate_unfamiliar_context
from  q_variant_mcq_engine import generate_qvariant_mcq
import os 


logging.basicConfig(level=logging.INFO)


# def run_topic():
# #     topic= [
# #     "Rotary Positional Embeddings (RoPE) vs absolute embeddings",
# #     "Attention behavior under long-context extrapolation",
# #     "Training–inference mismatch in machine learning systems",
# #     "CDN caching for personalized user content",
# #     "Cache invalidation under high write throughput",
# #     "Read-after-write consistency in globally distributed systems",
# #     "Overfitting despite strong offline evaluation metrics",
# #     "Data leakage through feature engineering pipelines",
# #     "Concept drift vs label drift in production ML",
# #     "Hot key problems in distributed caches",
# #     "Retry storms and cascading failures",
# #     "Leader election under network partitions",
# #     "Write amplification in LSM-tree databases",
# #     "Read replicas serving stale data",
# #     "Clock skew effects in distributed databases",
# #     "Load balancer behavior during partial outages",
# #     "DNS caching and propagation delays",
# #     "Cache stampede during traffic spikes",
# #     "Backpressure in streaming data pipelines",
# #     "Idempotency guarantees in payment systems",
# # ]

#     # topic=[
#     #     "EDA under sampling bias when logging drops low-activity users",
#     #     "Linear regression under multicollinearity when correlated features are added post-deployment",
#     #     "Data visualization under aggregation when percent metrics hide absolute change",
#     #     "RAG under stale embeddings when source documents update frequently",
#     #     "LLM behavior under long-context truncation beyond training limits",
#     #     "Rate limiting under retry amplification during partial service outages",
#     #     "DSA under adversarial input causing hash collision amplification",
#     #     "ML systems under offline–online feature skew after pipeline changes",
#     #     "Distributed caching under hot key amplification during traffic spikes"]
    
#     topic=[
#         # "ETL Pipeline under delayed upstream data",
#         # "Realtime recommendation system under cold-start users",
#         # "Distributed queue under uneven producer load",
#         # "Graph database under high fan-out queries",
#         # "ML feature store under schema evolution"
#         "Linear Regression under outlier data points",
#         "Neural Networks under vanishing gradients",
#         "Activation functions under various input distributions",
#         "Decision trees under noisy data",
#         "XGBoost and Random Forests failure conditions",
#         "K-Means clustering with non-spherical clusters",
#         "Various mutivariate graphs under different data distributions"
        
#     ]
#     questions={}
#     for i in topic:
#         logging.info(f"Generating questions for topic: {i}")

#         variants=generate_qvariant_unfamiliar_context(i)
#         questions[i]={
#             "topic:":i,
#             "questions":variants
#         }
#         time.sleep(20)
#         logging.info(f"Generated questions for topic: {i}")
        
        

#     output_file="nishchal_qvariant_engine.json"
#     with open(output_file,"w",encoding="utf-8") as f:
#         json.dump(questions,f,indent=2,ensure_ascii=False)
    
       

# if __name__ == "__main__":
#     run_topic()
    
    
# -------------------------------------------------------------------------------------------------------------

# OUTPUT_DIR = "outputs"
# OUTPUT_FILE = "mcqs.json"

def run_generation(topics,variants_per_topic):
    all_mcqs=[]
    
    for topic in topics:
        print("\n Generating MCQs for topic:{topic}")
        mcqs =generate_qvariant_mcq(topic,1)
        all_mcqs.extend(mcqs)
    return all_mcqs

def save_output(mcqs):
    output_dir = "outputs"
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, "dsa_smaran.json")
        
    
    with open(output_path,"w",encoding="utf-8") as f:
        json.dump(mcqs,f,indent=2)
    
    print(f"\nSaved {len(mcqs)} MCQs to {output_path}") 
            

if __name__ == "__main__":
    # 🔹 Topics to test your system
    topics = [
    # "Mutable default arguments in Python functions",
    # "Hash collisions in hash maps under adversarial input",
    # "Floating-point precision errors in financial calculations",
    # "Race conditions in multithreaded code",
    # "Deadlocks caused by lock ordering",
    # "Integer overflow in systems programming",
    # "Memory leaks in long-running services",
    # "Lazy evaluation pitfalls",
    # "Exception handling inside loops",
    # "Recursion depth limits and stack overflow"
    
    # "Binary search on nearly sorted data",
    # "Cache locality effects on algorithm performance",
    # "Worst-case behavior of quicksort",
    # "Amortized vs worst-case complexity confusion",
    # "Priority queue starvation scenarios",
    # "Bloom filter false positives",
    # "Graph traversal under memory constraints",
    # "Hash table resizing costs",
    # "Sliding window algorithms with skewed data",
    # "Heap fragmentation issues"
    "Circular linkedlist over Singly LinkedList"
    ]

    mcqs = run_generation(
        topics=topics,
        variants_per_topic=1
    )

    save_output(mcqs)
        