import streamlit as st
import requests
import json

# -------------------------------
# Config
# -------------------------------
API_URL = "http://localhost:8000/qpool/generate"

st.set_page_config(
    page_title="QPool Demo",
    layout="centered"
)

st.title("🧠 QPool – Question Generation Demo")
st.caption("FastAPI + QPool backend")

# -------------------------------
# Sidebar Controls
# -------------------------------
st.sidebar.header("Generation Options")

question_type = st.sidebar.selectbox(
    "Question Style",
    ["template", "paraphrase", "scenario"]
)

generate_distractors = st.sidebar.checkbox("Generate Distractors", value=True)

num_variants = st.sidebar.slider(
    "Number of Variants",
    min_value=1,
    max_value=4,
    value=1
)

# -------------------------------
# Input Area
# -------------------------------
st.subheader("Core Question Input")

core_question = st.text_area(
    "Base Question (used for paraphrase / scenario)",
    value="What is the derivative of x^2?"
)

answer = st.text_input(
    "Correct Answer",
    value="2x"
)

concept_tag = st.text_input(
    "Concept Tags (pipe separated)",
    value="calculus|derivative"
)

difficulty = st.selectbox(
    "Difficulty",
    ["easy", "medium", "hard"]
)

# Scenario Domain Selection (ONLY for scenario)
if question_type == "scenario":
    scenerio_domains = st.multiselect(
        "Scenario Domains",
        ["hospital", "education", "finance"],
        default=["finance"]
    )
else:
    scenerio_domains = None

# -------------------------------
# Template Inputs (ONLY for template)
# -------------------------------
template_stem = st.text_area(
    "Template Stem (use {{a}}, {{b}}, etc.)",
    value="What is the derivative of {{a}}x^2?"
)

template_vars = st.text_area(
    "Template Variables (JSON)",
    value=json.dumps(
        {
            "a": [2, 3, 4]
        },
        indent=2
    )
)
# ADD THIS FORMULA FIELD
formula = st.text_input(
        "Formula (use Python math with variables, e.g., a**2)",
        value="a**2"
    )
# -------------------------------
# Generate Button
# -------------------------------
if st.button("🚀 Generate Question"):

    template_config = None

    if question_type == "template":
        try:
            template_config = {
                "template_stem": template_stem,
                "variables": json.loads(template_vars),
                "formula":formula
            }
        except json.JSONDecodeError as e:
            st.error("❌ Template variables must be valid JSON")
            st.code(str(e))
            st.stop()

    payload = {
        "question_id": "Q_CALC_001",
        "base_stem": core_question,
        "base_answer": answer,
        "difficulty": difficulty,
        "concept_tags": concept_tag.split("|"),

        "questions_metadata": {
            "is_template": question_type == "template",
            "template_config": template_config
        },

        "generation_config": {
            "transformations": [question_type],
            "variants": num_variants,
            "scenerio_domains": scenerio_domains,
            "generate_distractors": generate_distractors
        }
    }

    # DEBUG (optional but recommended)
    st.subheader("📦 Payload Sent to API")
    st.json(payload)

    with st.spinner("Generating questions..."):
        response = requests.post(API_URL, json=payload, timeout=60)

        if response.status_code != 200:
            st.error("❌ Validation Error from API")
            st.json(response.json())
            st.stop()

        data = response.json()

    # -------------------------------
    # Output Display
    # -------------------------------
    st.success("✅ Generation Successful!")
    st.subheader("🔍 Raw API Response")
    st.json(data)
    
    st.subheader(f"📊 Summary: {len(data['variants'])} question(s) generated")

    for i, q in enumerate(data["variants"], start=1):
        st.markdown(f"### Variant {i}")

        st.write("**Question:**")
        st.info(q["stem"])

        st.write("**Answer:**")
        # Check if answer is a list or string
        if isinstance(q["answer"], list):
            st.warning(f"⚠️ Answer is a list ({len(q['answer'])} items) - This should be a single value!")
            for j, ans in enumerate(q["answer"]):
                st.code(f"[{j}] {ans}")
        else:
            st.code(q["answer"])

        if "distractors" in q and q["distractors"]:
            st.write("**Distractors:**")
            if isinstance(q["distractors"], list):
                for d in q["distractors"]:
                    st.write(f"• {d}")
            else:
                st.write(q["distractors"])

        st.divider()
