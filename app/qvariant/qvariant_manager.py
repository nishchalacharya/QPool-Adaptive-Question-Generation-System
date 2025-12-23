from qvariant_engine import generate_qvariant_unfamiliar_context
import logging
import time
import json


def run_topic():
#     topic= [
#     "Rotary Positional Embeddings (RoPE) vs absolute embeddings",
#     "Attention behavior under long-context extrapolation",
#     "Training–inference mismatch in machine learning systems",
#     "CDN caching for personalized user content",
#     "Cache invalidation under high write throughput",
#     "Read-after-write consistency in globally distributed systems",
#     "Overfitting despite strong offline evaluation metrics",
#     "Data leakage through feature engineering pipelines",
#     "Concept drift vs label drift in production ML",
#     "Hot key problems in distributed caches",
#     "Retry storms and cascading failures",
#     "Leader election under network partitions",
#     "Write amplification in LSM-tree databases",
#     "Read replicas serving stale data",
#     "Clock skew effects in distributed databases",
#     "Load balancer behavior during partial outages",
#     "DNS caching and propagation delays",
#     "Cache stampede during traffic spikes",
#     "Backpressure in streaming data pipelines",
#     "Idempotency guarantees in payment systems",
# ]

    # topic=[
    #     "EDA under sampling bias when logging drops low-activity users",
    #     "Linear regression under multicollinearity when correlated features are added post-deployment",
    #     "Data visualization under aggregation when percent metrics hide absolute change",
    #     "RAG under stale embeddings when source documents update frequently",
    #     "LLM behavior under long-context truncation beyond training limits",
    #     "Rate limiting under retry amplification during partial service outages",
    #     "DSA under adversarial input causing hash collision amplification",
    #     "ML systems under offline–online feature skew after pipeline changes",
    #     "Distributed caching under hot key amplification during traffic spikes"]
    
    topic=[
        "ETL Pipeline under delayed upstream data",
        "Realtime recommendation system under cold-start users",
        "Distributed queue under uneven producer load",
        "Graph database under high fan-out queries",
        "ML feature store under schema evolution"
        
    ]
    questions={}
    for i in topic:
        logging.info(f"Generating questions for topic: {i}")

        variants=generate_qvariant_unfamiliar_context(i)
        questions[i]={
            "topic:":i,
            "questions":variants
        }
        time.sleep(20)
        logging.info(f"Generated questions for topic: {i}")

    output_file="qvariant_unfamiliar_context_questions_final55.json"
    with open(output_file,"w",encoding="utf-8") as f:
        json.dump(questions,f,indent=2,ensure_ascii=False)
    

       



if __name__ == "__main__":
    run_topic()
            


        