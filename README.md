# qpool
Question Pool

# QPool - Question Generation & Paraphrasing System

QPool is an automated system for generating and paraphrasing educational questions using templates, formulas, and AI-powered paraphrasing engines.

## Project Overview

QPool helps educators and content creators:
- Generate multiple question variants from templates with variable combinations
- Automatically evaluate mathematical formulas in answers
- Paraphrase questions using AI (Gemini, Groq)
- Maintain question metadata (difficulty, concepts, type)
- Scale content creation efficiently

## Directory Structure

```
qpool/
├── data/
│   ├── math.json                    # Core question templates
│   ├── final_check.json             # Questions ready for paraphrasing
│   └── final_questions_gemini.json  # Output paraphrased questions
├── app/
│   ├── template_generation/
│   │   ├── template_engine.py       # Jinja2-based template rendering
│   │   ├── combinator.py            # Generate variable combinations
│   │   └── formula_evaluator.py     # Evaluate mathematical formulas
│   ├── paraphasing/
│   │   ├── paraphrase_manager.py    # Main paraphrasing orchestrator
│   │   ├── paraphasing_engine.py    # Gemini & Groq API calls
│   │   └── paraphase_utils.py       # Utility functions
│   └── __init__.py
├── outputs/
│   └── generated_questions.json     # Generated question output
├── main.py                          # Template-based question generation
└── README.md                        # This file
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
   pip install jinja2 google-generativeai groq
   ```

4. **Configure API Keys:**
   Create a `.env` file in the root directory:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   GROQ_API_KEY=your_groq_api_key_here
   ```

## Usage

### Step 1: Generate Questions from Templates

Use `main.py` to generate question variants:

```bash
python main.py
```

**Configuration in `main.py`:**
```python
generate_questions(
    template_file="./data/math.json",
    output_file="./outputs/generated_questions.json"
)
```

**Input:** `math.json` with templates and variable ranges  
**Output:** `generated_questions.json` with all combinations

### Step 2: Paraphrase Generated Questions

Use `paraphrase_manager.py` to generate AI paraphrases:

```bash
cd app/paraphasing
python paraphrase_manager.py
```

**Configuration in `paraphrase_manager.py`:**
```python
paraphrase_all_questions(
    core_path="../../data/final_check.json",
    output_path="../../data/final_questions_gemini.json",
    n_variants=5  # Number of paraphrase variants per question
)
```

**Input:** Core questions JSON  
**Output:** JSON with paraphrased variants and quality metrics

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

### `paraphasing_engine.py`
- **Function:** `generate_paraphrases_gemini(text, n_variants, tone, complexity)`
- **Function:** `generate_paraphrases_groq(text, n_variants, tone, complexity)`
- Calls AI APIs to generate paraphrases

### `paraphase_utils.py`
- **Function:** `map_difficulty_to_complexity(difficulty)`: Converts difficulty level to complexity for AI
- **Function:** `evaluate_paraphrase_quality(original, paraphrases)`: Calculates quality metrics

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

### ImportError: cannot import name 'render_template'
- Ensure `template_engine.py` defines `render_template()`
- Verify Jinja2 is installed: `pip install jinja2`

### FileNotFoundError for input JSON
- Check file paths in `main.py` and `paraphrase_manager.py`
- Ensure `data/` directory exists with required JSON files

### API Rate Limit Errors
- Increase `time.sleep()` in `paraphrase_manager.py`
- Check API quota in respective consoles

### Formula Evaluation Errors
- Verify formula uses valid operators: `+`, `-`, `*`, `/`, `**`
- Use `**` for exponentiation, not `^`
- Scientific notation supported: `1.68e-8`


## Contributing

For issues or feature requests, please raise an issue or submit a pull request.

## License



---

**Last Updated:** November 17, 2025