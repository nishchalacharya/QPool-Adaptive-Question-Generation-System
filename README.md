

# QPool - Advanced Question Generation System
QPool is an automated system for generating and paraphrasing educational questions using templates, formulas, and AI-powered paraphrasing/scenerio engines along with distractors.


## Features

- **Template-Based Generation** – Create thousands of questions from a single template using variable combinations
- **Safe Formula Evaluation** – Automatically compute and validate mathematical answers
- **AI-Powered Paraphrasing** – Generate diverse rewordings (Gemini primary, Groq fallback)
- **Scenario-Based Questions** – Transform abstract problems into real-world contexts
- **Intelligent Distractor Generation** – Plausible wrong answers using:
  - Numeric agents (off-by-one, wrong operations)
  - LLM agents (Groq-powered misconceptions)
  - Hybrid agents (database lookup → fallback to LLM)
- **Question Variants (qvariant)** – Create unfamiliar contexts suitable for interviews or advanced testing
- **Full MCQ Support** – Always generates correct answer + distractors
- **Metadata-Rich Output** – Difficulty, concept tags, source tracking, quality metrics
- **FastAPI Backend** – Ready for integration into web apps or automation pipelines

## Fixed  Pipeline (Current Flow)

The generation pipeline now follows a clean, user-controlled 
**3-step process**:
```
┌─────────────────────────────────────────────────────────────────┐
│  STEP 1: Template Generation                              ✓ Always
│  • Input: Question template with variables                  Runs
│  • Output: Multiple questions from template combinations
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STEP 2: Choose ONE Variation Method (User Selects)         
│                                                           
│  Option A: No Variation    Option B: Scenario    Option C: Paraphrase
│  ───────────────────       ──────────────────     ────────────────
│  • Keep templates as-is    • Rewrite in a         • Rewrite with
│  • Go directly to step 3   • scenario context     • different wording
│  • Fast processing         • More creative        • More diversity
│                                                           
│  ✨ User chooses in UI or via include_scenarios / include_paraphrases flags
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  STEP 3: Distractor Generation                            ✓ Always
│  • Input: Question + Answer                             Runs
│  • Output: Distractors added to each question
│  • Uses updated stem from Step 2 (if variation applied)
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    Final Questions with MCQ Options
```



## Directory Structure


```
qpool/
├── data/
│   ├── math.json                    # Core question templates (input)
│   ├── final_check.json             # Questions ready for paraphrasing/checking
│   └── final_questions_gemini.json  # Final paraphrased questions from Gemini
├── outputs/
│   └── generated_questions.json     # Main final output (all generated questions)
├── api/
│   └── generate.py                  # FastAPI endpoint(s) for triggering generation
├── orchestrator/
│   └── pipeline.py                  # Central controller: coordinates all stages
├── adapters/
│   ├── template_adapter.py          # Template-based generation logic
│   ├── distractor_adapter.py        # MCQ distractor generation
│   └── paraphrase_adapter.py        # Fallback/general paraphrasing
├── schemas/
│   └── qpool_schema.py              # Pydantic models for requests/responses
├── app/
│   ├── template_generation/
│   │   ├── combinator.py            # Generate variable combinations
│   │   ├── template_engine.py       # Jinja2 template rendering
│   │   ├── formula_evaluator.py     # Safe evaluation of math formulas
│   │   └── __init__.py
│   ├── paraphrasing/
│   │   ├── paraphrase_manager.py    # Orchestrates paraphrasing (batches, retries)
│   │   ├── paraphrasing_engine.py   # Direct calls to Gemini & Groq(recommended gemini 2.5pro model)
│   │   ├── paraphrase_utils.py      # parsing, cleaning prompt and checking paraphrased semantic meaning with base to validate 
│   │   └── __init__.py
│   ├── scenario_generation/
│   │   ├── scenario_manager.py      # Main orchestrator for real-world scenarios
│   │   ├── scenario_engine.py       # Gemini/Groq calls for scenario creation
│   │   └── __init__.py
│   ├── distractor_generation/
│   │   ├── distractor_manager.py    # Main orchestrator for distractors
        ├── utils.py    # Evaluation fxns like Sequence Matcher,correct answer to validate distractors
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── hybrid_agent.py      # Checks DB for misconceptions → fallback to LLM
│   │   │   ├── llm_agent.py         # Uses Groq for highly plausible wrong answers
│   │   │   └── numeric_agent.py     # Math-based wrong answers (e.g., off-by-one, wrong operation)
│   │   └── __init__.py
│   ├── qvariant/
│   │   ├── qvariant_manager.py      # Orchestrator for question variants
│   │   ├── qvariant_engine.py       # For subjective/non-MCQ variants (Groq)
│   │   ├── q_variant_mcq_engine.py  # For MCQ variants + correct/incorrect options
        ├── qvariant_streamlit.py    # streamlit file for its demo
│   │   ├── utils.py                 # Shared utilities for qvariant module
│   │   └── __init__.py
│   └── __init__.py
├── main.py                              # FastAPI app entry point
├── config.py                            # configuration for distractor generator 
├── demo/
│   └── app.py                           # streamlit file 
├── requirements.txt                     # packages with their versions   
└── README.md                     # This file

```

## Features

### 1. Template-Based Question Generation
- Define question templates with variable placeholders (`{{variable}}`)
- Specify variable ranges for automatic combination generation
- Support for formula-based answers
- Automatic answer evaluation

### 2. AI-Powered Paraphrasing
- Generate multiple paraphrase variants per question
- Supports multiple AI models:
  - **Gemini**: Advanced paraphrasing with complexity control
  - **Groq**: Fast inference alternative
- Tone control: neutral, formal, casual
- Complexity levels: beginner, intermediate, advanced
- Evaluation used: Sentence Transformer to capture semantic meaning between paraphrased versions and real one and filter wrong ones.

### 3 .AI Powered Scenerio Adder
- Generate questions adding scenerio to core question without changing their concepts and answers.
- Uses Groq llama-70b-versatile model
- Controls scenerio in various sectors like education,health,finance which can be passed to model as a paramters.


### 4 . Agent Based Distractor Generator
The system follows a multi-agent, intelligent classification approach with validation. Here's the flow
Core Steps:

Answer Classification → Categorize the correct answer as:

Pure Numeric (integers, floats, fractions, π)
Numeric-like (values with units/words: "78%", "Approximately 68")
Textual (conceptual, theoretical, coding answers)
Agent Selection & Generation → Based on answer type and question type.

The agents made for it are as:
- NumericAgent: Handles pure numeric answers using mathematical error patterns (off-by-one, arithmetic mistakes, fraction errors)
- LLMAgent: Uses Groq API to generate misconception-based distractors for textual/complex answers
- HybridAgent: Database-first fallback approach — tries misconceptions DB first, then LLM if needed

Key Features:
Key Features:
- Smart fallback chain: Database → LLM → Numeric patterns
- Misconceptions-driven: Distractors represent real student mistakes, not random wrong answers
- Type-aware: Different strategies for math vs. conceptual questions
- Evaluation: Uses Sequence Matcher to check similar misconceptions distractors and Validate if generated distractors is true answer.

### 5. Qvariant for unfamiliar context
It's a system that creates scenario-based, hard-thinking questions — not simple factual questions.
Core Steps:
- Take a Topic → Input: "topics/Learning Objectives"

Generate the Question → AI creates ONE realistic but tricky scenario:

Describes a real system with a hidden problem
Appears simple on surface
Requires deep reasoning to solve
NOT just asking "what is X?" or "define Y?"
Create Multiple Choice Answers → AI generates:
1 Correct Answer = True explanation of the hidden bottleneck
3 Wrong Answers = Common misconceptions students would have
All 4 sound equally confident & plausible



### 5. Question Metadata
Each question includes:
- `core_id`: Unique identifier
- `stem`: Question text
- `answer`/`answer_formula`: Expected answer
- `type`: Question type (mathematical, conceptual, theoretical)
- `difficulty`: Level (easy, medium, hard)
- `concept_tag`: Educational concept category
- `variables`: Parameter ranges for  template based question generation

## Installation

### Prerequisites
- Python 3.8+
- Virtual environment (venv)

### Setup

1. **Clone the repository:**
   ```bash
   git clone <repo>
   cd qpool
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r  requirements.txt
   ```

4. **Configure API Keys:**
   Create a `.env` file in the root directory:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. **Configure  FASTAPI:**
   ```bash
   uvicorn main:app --reload
   ```
4. **Configure  streamlit :**
change path to demo inside qpool and then run
 ```bash
  streamlit run  app.py
   ```


## Data Format

### Input Template (math.json)

```json
{
  "core_id": "MATH001",
  "stem": "Find the derivative of f(x) = {{coefficient}}x^2 + {{constant}}.",
  "answer_formula": "2*{{coefficient}}*x",
  "variables": {
    "coefficient": [1, 2, 3],
    "constant": [1, 4, 7]
  },
  "type": "mathematical",
  "difficulty": "easy",
  "concept_tag": "derivatives"
}
```

### Output 

```json
{
  "core_id": "MATH001",
  "question": "Find the derivative of f(x) = 2x^2 + 4.",
  "variables": {"coefficient": 2, "constant": 4},
  "answer": "4x",
  "type": "mathematical",
  "difficulty": "easy",
  "concept_tag": "derivatives"
}
```

### Paraphrased Output 

```json
{
  "core_id": "MATH001",
  "original_stem": "Find the derivative of f(x) = 2x^2 + 4.",
  "paraphrased_versions": [
    "Determine the derivative of the function f(x) = 2x² + 4.",
    "What is the derivative with respect to x for f(x) = 2x² + 4?",
    "Calculate d/dx of f(x) = 2x² + 4."
    
  ],
  "difficulty": "easy",
  "concept_tag": "derivatives",
  "quality_metrics": {
    "average_similarity": 0.85,
    "diversity_score": 0.72
  }
}
```

### Scenerio output
```json
{
  "core_id": "DSA001",
  "original_stem": "What is the time complexity of the binary search algorithm in a sorted dataset?",
  "scenerio_versions": [
        "A hospital stores patient records in a sorted database by patient ID. To quickly locate a specific patient’s record, which algorithm should be used, and what is its time complexity?",
        "A digital library organizes books by ISBN in ascending order. To find a specific book efficiently, which algorithm would be most suitable, and what is its time complexity?",
        "An online store maintains a sorted list of product SKUs. To check if a product is in stock, which algorithm should be applied, and what is its time complexity?",
        "A space research center keeps a sorted list of star coordinates. To locate a specific star, which algorithm is optimal, and what is its time complexity?"
    
  ],
  "difficulty": "easy",
  "concept_tag": "Binary_Search/DSA",
  "quality_metrics": {
    "average_similarity": 0.85,
    
  }
}
```

### Distractor Generator Output:
```json
{
      "core_id": "DSA020",
      "stem": "What is the worst-case time complexity of binary search?",
      "answer": "O(log n)",
      "type": "theoretical",
      "difficulty": "easy",
      "concept_tag": "searching_algorithms",
      "distractors": [
        {
          "text": "O(1)",
          "type": "theoretical",
          "source": "llm",
          "rationale": "incorrectly assuming that binary search can always find the target in constant time, regardless of the size of the input",
          "_sim": 0.5
        },
        {
          "text": "O(n^2)",
          "type": "theoretical",
          "source": "llm",
          "rationale": "mistaking binary search for an algorithm with quadratic time complexity, such as bubble sort",
          "_sim": 0.5714285714285714
        },
        {
          "text": "O(n)",
          "type": "theoretical",
          "source": "llm",
          "rationale": "confusing binary search with linear search, which has a time complexity of O(n)",
          "_sim": 0.6666666666666666
        }
      ]
    }

```

### Qvariant for Unfamiliar context  Output:
```json
  {
    "id": "q_98e8485e",
    "topic": "Linear Regression under outlier data points",
    "type": "scenario_mcq",
    "question": "A data scientist is building a linear regression model to predict house prices based on their size. The dataset contains 1000 samples, but upon closer inspection, it's noticed that 10 of the data points have house prices that are significantly higher than the rest, likely due to being located in a highly exclusive neighborhood. When the model is trained on the entire dataset, the coefficient of determination (R-squared) is 0.6. However, when the 10 outlier data points are removed, the R-squared increases to 0.8. What is the most likely reason for this improvement in model fit?",
    "correct_answer": {
      "id": "opt_correct",
      "text": "The presence of the outlier data points was causing the model to overfit to these extreme values, resulting in a poorer fit to the rest of the data. By removing the outliers, the model is able to focus on the underlying pattern in the majority of the data, leading to an improvement in the R-squared value."
    },
    "distractors": [
      {
        "id": "opt_d1",
        "text": "The removal of the outlier data points reduced the overall variance in the dataset, allowing the model to capture more of the signal and resulting in a higher R-squared value.",
        "misconception": "Confusing the concept of variance with the concept of model fit"
      },
      {
        "id": "opt_d2",
        "text": "The model was originally suffering from underfitting due to the limited number of data points, but the removal of the outliers allowed the model to capture more complex patterns in the data, leading to an improvement in the R-squared value.",
        "misconception": "Misunderstanding the relationship between model complexity and the number of data points"
      },
      {
        "id": "opt_d3",
        "text": "The outlier data points were causing the model to have a biased estimate of the regression coefficients, but the removal of these points allowed the model to converge to the true population parameters, resulting in a higher R-squared value.",
        "misconception": "Confusing the concept of bias in model estimates with the concept of model fit"
      }
    ]
  }
```



## Key Modules

### `template_engine.py`
- **Function:** `render_template(template_str, variables)`
- Uses Jinja2 to render templates with variable substitution
- Handles complex template syntax

### `combinator.py`
- **Function:** `generate_combinations_of_data(variables)`
- Creates Cartesian product of all variable combinations
- Optimizes for large variable sets

### `formula_evaluator.py`
- **Function:** `evaluate_Formula(formula_str)`
- Safely evaluates mathematical expressions
- Supports: +, -, *, /, ** (power), sqrt(), sin(), cos(), exp(), log()



## Configuration

### Difficulty → Complexity Mapping
| Difficulty | Complexity |
|------------|------------|
| easy       | beginner   |
| medium     | intermediate |
| hard       | advanced   |

### Supported Question Types
- `mathematical`: Computational/formula-based
- `conceptual`: Explanation/understanding
- `theoretical`: Theory/principles

### Supported Concept Tags
- `derivatives`, `integration`, `anti_derivatives`
- `projectile_motion`, `work_energy`, `kinematics`, `gravitation`
- `fluid_mechanics`, `energy`, `collisions`, `circular_motion`
- `thermodynamics`, `optics`, `electricity`, `quantum_physics`

## API Requirements

### Gemini API
- Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
- Models:  `gemini-2.5-pro`

### Groq API
- Get API key from [Groq Console](https://console.groq.com)
- Models:  `llama-3.1-70b-versatile`

## Performance Notes

- **Generation Speed:** ~1 question/sec (depends on variable combinations)
- **Paraphrasing Speed:** ~2 sec/question (includes API latency + rate limiting)
- **Typical Workflow:** 100 templates → 500+ generated questions → 2500+ paraphrases

## Troubleshooting

### API Rate Limit Errors
- Increase `time.sleep()` in `paraphrase_manager.py`
- Check API quota in respective consoles

### Formula Evaluation Errors
- Verify formula uses valid operators: `+`, `-`, `*`, `/`, `**`
- Use `**` for exponentiation, not `^`
- Scientific notation supported: `1.68e-8`

