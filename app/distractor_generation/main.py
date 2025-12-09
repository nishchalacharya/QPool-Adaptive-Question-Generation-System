# main.py - The ONE AND ONLY entry point
"""
Main entry point for Distractor Generator.
Loads questions from JSON, generates distractors, saves results.
"""

import json
import os
from distractor_manager import DistractorManager
from config import Config

def load_questions(filepath: str):
    """Load questions from JSON file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
            # Handle different JSON structures
            if isinstance(data, list):
                return data
            elif isinstance(data, dict):
                if "questions" in data:
                    return data["questions"]
                elif "core_id" in data:  # Single question
                    return [data]
            return []
            
    except FileNotFoundError:
        print(f"❌ Error: File '{filepath}' not found.")
        print("Please create 'questions.json' with your questions.")
        return None
    except json.JSONDecodeError:
        print(f"❌ Error: '{filepath}' is not valid JSON.")
        return None

def save_results(results, output_file: str):
    """Save results to JSON file."""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"✅ Results saved to '{output_file}'")

def print_question_summary(question):
    """Print a summary of question with distractors."""
    print(f"\n📋 Question ID: {question.get('core_id', 'N/A')}")
    print(f"   Type: {question.get('type', 'N/A')}")
    print(f"   Concept: {question.get('concept_tag', 'N/A')}")
    
    if 'distractors' in question:
        print(f"   Distractors generated: {len(question['distractors'])}")
        
        # Show distractor types
        type_counts = {}
        for d in question['distractors']:
            dtype = d.get('type', 'unknown')
            type_counts[dtype] = type_counts.get(dtype, 0) + 1
        
        print(f"   Types: {', '.join([f'{k}({v})' for k, v in type_counts.items()])}")
    else:
        print("   ❌ No distractors generated")

def main():
    """Main function - run the entire pipeline."""
    print("=" * 70)
    print("🤖 AGENTIC DISTRACTOR GENERATOR")
    print("=" * 70)
    
    # Step 1: Load configuration
    config = Config()
    
    # Step 2: Initialize the orchestrator
    print("\n🔧 Initializing Distractor Manager...")
    manager = DistractorManager(config)
    print("✅ Distractor Manager ready!")
    
    # Step 3: Load questions from JSON file
    print("\n📂 Loading questions from 'questions.json'...")
    questions = load_questions("core.json")
    
    if not questions:
        print("\n💡 Example 'questions.json' format:")
        print('''[
  {
    "core_id": "DL001",
    "stem": "Your question here",
    "answer": "Correct answer here",
    "type": "conceptual",
    "difficulty": "medium",
    "concept_tag": "your_topic"
  }
]''')
        return
    
    print(f"✅ Loaded {len(questions)} questions")
    
    # Step 4: Process each question
    print("\n🚀 Generating distractors...")
    print("-" * 70)
    
    results = []
    
    for i, question in enumerate(questions, 1):
        print(f"\n[{i}/{len(questions)}] Processing: {question.get('core_id', f'Q{i}')}")
        
        # Generate distractors
        distractors = manager.generate_distractors(question)
        
        # Add to results
        question_with_distractors = question.copy()
        question_with_distractors["distractors"] = distractors
        results.append(question_with_distractors)
        
        # Print summary
        print_question_summary(question_with_distractors)
    
    # Step 5: Save results
    print("\n" + "=" * 70)
    print("💾 Saving results...")
    save_results(results, "output_with_distractors.json")
    
    # Step 6: Final summary
    print("\n" + "=" * 70)
    print("📊 FINAL SUMMARY")
    print("=" * 70)
    
    total_questions = len(results)
    total_distractors = sum(len(q.get("distractors", [])) for q in results)
    avg_distractors = total_distractors / total_questions if total_questions > 0 else 0
    
    print(f"📈 Questions processed: {total_questions}")
    print(f"📈 Total distractors generated: {total_distractors}")
    print(f"📈 Average per question: {avg_distractors:.1f}")
    
    # Detailed breakdown
    print("\n📊 Breakdown by type:")
    all_distractors = [d for q in results for d in q.get("distractors", [])]
    
    if all_distractors:
        # Count by type
        type_counts = {}
        source_counts = {}
        
        for d in all_distractors:
            dtype = d.get("type", "unknown")
            source = d.get("source", "unknown")
            
            type_counts[dtype] = type_counts.get(dtype, 0) + 1
            source_counts[source] = source_counts.get(source, 0) + 1
        
        print("  Types:")
        for dtype, count in type_counts.items():
            percentage = (count / total_distractors) * 100
            print(f"    • {dtype}: {count} ({percentage:.1f}%)")
        
        print("\n  Sources:")
        for source, count in source_counts.items():
            percentage = (count / total_distractors) * 100
            print(f"    • {source}: {count} ({percentage:.1f}%)")
    
    print("\n🎉 Distractor generation complete!")
    print("📁 Check 'output_with_distractors.json' for full results")

if __name__ == "__main__":
    main()