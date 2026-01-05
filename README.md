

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

## Fixed & Improved Pipeline (Current Flow)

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
│   │   ├── paraphrasing_engine.py   # Direct calls to Gemini & Groq
│   │   ├── paraphrase_utils.py      # Prompt building, parsing, cleaning
│   │   └── __init__.py
│   ├── scenario_generation/
│   │   ├── scenario_manager.py      # Main orchestrator for real-world scenarios
│   │   ├── scenario_engine.py       # Gemini/Groq calls for scenario creation
│   │   └── __init__.py
│   ├── distractor_generation/
│   │   ├── distractor_manager.py    # Main orchestrator for distractors
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── hybrid_agent.py      # Checks DB for misconceptions → fallback to LLM
│   │   │   ├── llm_agent.py         # Uses Groq for highly plausible wrong answers
│   │   │   └── numeric_agent.py     # Math-based wrong answers (e.g., off-by-one, wrong operation)
│   │   └── __init__.py
│   ├── qvariant/
│   │   ├── qvariant_manager.py      # Orchestrator for question variants
│   │   ├── qvariant_engine.py       # For subjective/non-MCQ variants (Gemini/Groq)
│   │   ├── q_variant_mcq_engine.py  # For MCQ variants + correct/incorrect options
│   │   ├── utils.py                 # Shared utilities for qvariant module
│   │   └── __init__.py
│   └── __init__.py
├── main.py                              # FastAPI app entry point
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

### 3. Question Metadata
Each question includes:
- `core_id`: Unique identifier
- `stem`: Question text
- `answer`/`answer_formula`: Expected answer
- `type`: Question type (mathematical, conceptual, theoretical)
- `difficulty`: Level (easy, medium, hard)
- `concept_tag`: Educational concept category
- `variables`: Parameter ranges for generation

## Installation

### Prerequisites
- Python 3.8+
- Virtual environment (venv)

### Setup

1. **Clone the repository:**
   ```bash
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
changed path to demo inside qpool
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

### Output (generated_questions.json)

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

### Paraphrased Output (final_questions_gemini.json)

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
- Models: `gemini-pro`, `gemini-2.5-pro`

### Groq API
- Get API key from [Groq Console](https://console.groq.com)
- Models: `mixtral-8x7b-32768`, `llama-2-70b-chat`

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

