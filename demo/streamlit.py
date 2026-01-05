import streamlit as st
import requests
import json
from typing import Optional

# -------------------------------
# Config
# -------------------------------
API_URL = "http://localhost:8000/qpool/generate"

st.set_page_config(
    page_title="QPool Generator",
    page_icon="🧠",
    layout="wide"
)

# Custom CSS for styling
st.markdown("""
<style>
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        border-radius: 8px 8px 0px 0px;
        padding: 10px 20px;
        background-color: #f0f2f6;
    }
    .stTabs [aria-selected="true"] {
        background-color: #4a86e8 !important;
        color: white !important;
    }
    .question-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin: 10px 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .answer-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .distractor-card {
        background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
        color: white;
        padding: 10px;
        border-radius: 8px;
        margin: 5px 0;
    }
    .example-card {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        padding: 15px;
        border-radius: 12px;
        margin: 10px 0;
        cursor: pointer;
        transition: transform 0.3s;
    }
    .example-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
    }
    .header-text {
        background: linear-gradient(45deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: bold;
    }
    .success-message {
        padding: 10px;
        background-color: #d4edda;
        color: #155724;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------
# Example Presets
# -------------------------------
EXAMPLES = {
    "template": {
        "name": "Math Template Question",
        "description": "Generate multiple math questions from a template",
        "core_question": "What is the derivative of x^2?",
        "answer": "2x",
        "question_type": "template",
        "difficulty": "medium",
        "concept_tags": "calculus|derivative|mathematics",
        "template_stem": "What is the derivative of {{coefficient}}x^2?",
        "formula": "2*coefficient*x",
        "template_vars": {
            "coefficient": [2, 3, 4, 5],
            "x": [1, 2, 3]
        },
        "num_variants": 3,
        "generate_distractors": True
    },
    "paraphrase": {
        "name": "Physics Paraphrase",
        "description": "Generate paraphrased versions of a physics question",
        "core_question": "What is Newton's Second Law of Motion?",
        "answer": "F = ma",
        "question_type": "paraphrase",
        "difficulty": "easy",
        "concept_tags": "physics|newton|laws",
        "num_variants": 4,
        "generate_distractors": True
    },
    "scenario": {
        "name": "Finance Scenario",
        "description": "Contextual finance question in different scenarios",
        "core_question": "Calculate compound interest",
        "answer": "A = P(1 + r/n)^(nt)",
        "question_type": "scenario",
        "difficulty": "medium",
        "concept_tags": "finance|mathematics|interest",
        "scenerio_domains": ["finance", "education", "business"],
        "num_variants": 3,
        "generate_distractors": True
    },
    "biology": {
        "name": "Biology MCQ",
        "description": "Biology multiple choice question with distractors",
        "core_question": "What is the powerhouse of the cell?",
        "answer": "Mitochondria",
        "question_type": "paraphrase",
        "difficulty": "easy",
        "concept_tags": "biology|cell|science",
        "num_variants": 2,
        "generate_distractors": True
    },
    "programming": {
        "name": "Programming Template",
        "description": "Generate coding questions with different variables",
        "core_question": "What does this Python function return?",
        "answer": "42",
        "question_type": "template",
        "difficulty": "hard",
        "concept_tags": "programming|python|functions",
        "template_stem": "What does f({{n}}) return if def f(x): return x*2?",
        "formula": "n*2",
        "template_vars": {
            "n": [5, 10, 15, 20]
        },
        "num_variants": 4,
        "generate_distractors": True
    }
}

# -------------------------------
# Header
# -------------------------------
col1, col2 = st.columns([1, 3])
with col1:
    st.image("https://cdn-icons-png.flaticon.com/512/2621/2621303.png", width=100)
with col2:
    st.title("🧠 QPool Generator")
    st.caption("Intelligent Question Generation System")

# -------------------------------
# Example Selector
# -------------------------------
st.sidebar.markdown('<h2 class="header-text">🎯 Quick Examples</h2>', unsafe_allow_html=True)

st.sidebar.markdown("### Try these examples:")

# Create example buttons in sidebar
selected_example = None
for key, example in EXAMPLES.items():
    if st.sidebar.button(
        f"📚 {example['name']}",
        key=f"example_{key}",
        use_container_width=True
    ):
        selected_example = key

st.sidebar.markdown("---")

# -------------------------------
# Sidebar Configuration
# -------------------------------
with st.sidebar:
    st.markdown('<h2 class="header-text">⚙️ Configuration</h2>', unsafe_allow_html=True)
    
    with st.expander("Generation Settings", expanded=True):
        question_type = st.selectbox(
            "Question Type",
            ["template", "paraphrase", "scenario"],
            help="Choose the transformation type"
        )
        
        num_variants = st.slider(
            "Number of Variants",
            min_value=1,
            max_value=10,
            value=3,
            help="How many different versions to generate"
        )
        
        generate_distractors = st.checkbox(
            "Generate Distractors", 
            value=True,
            help="Create wrong answer options"
        )
    
    with st.expander("Advanced Options", expanded=False):
        difficulty = st.select_slider(
            "Difficulty Level",
            options=["easy", "medium", "hard"],
            value="medium"
        )
        
        concept_tags = st.text_input(
            "Concept Tags",
            value="mathematics|calculus",
            help="Separate with |"
        )

# -------------------------------
# Main Content - Tab Layout
# -------------------------------
tab1, tab2, tab3 = st.tabs(["📝 Input", "⚡ Generate", "📊 Output"])

with tab1:
    st.markdown('<h2 class="header-text">📝 Question Input</h2>', unsafe_allow_html=True)
    
    # Example Load Notification
    if selected_example:
        example = EXAMPLES[selected_example]
        st.markdown(f"""
        <div class="success-message">
            ✅ Loaded Example: <strong>{example['name']}</strong><br/>
            {example['description']}
        </div>
        """, unsafe_allow_html=True)
        
        # Update session state with example values
        st.session_state.loaded_example = example
    
    # Load example values if selected
    if 'loaded_example' in st.session_state:
        example = st.session_state.loaded_example
        # Note: We'll use these values in the form, but Streamlit widgets
        # need to be created before we can set their values
        pass
    
    # Core Question Input
    with st.container():
        st.subheader("📋 Base Question")
        
        # Use example value if loaded
        if 'loaded_example' in st.session_state:
            default_question = st.session_state.loaded_example['core_question']
            default_answer = st.session_state.loaded_example['answer']
            default_tags = st.session_state.loaded_example['concept_tags']
            default_difficulty = st.session_state.loaded_example['difficulty']
        else:
            default_question = "What is the derivative of x^2?"
            default_answer = "2x"
            default_tags = "mathematics|calculus"
            default_difficulty = "medium"
        
        core_question = st.text_area(
            "Question Stem",
            value=default_question,
            height=100,
            help="The base question to transform",
            key="core_question_input"
        )
        
        col_a, col_b = st.columns(2)
        with col_a:
            answer = st.text_input(
                "Correct Answer",
                value=default_answer,
                help="The expected correct answer",
                key="answer_input"
            )
        with col_b:
            question_id = st.text_input(
                "Question ID",
                value="Q_CALC_001",
                help="Unique identifier for the question",
                key="question_id_input"
            )
    
    # Conditional Inputs based on Question Type
    if question_type == "template":
        st.markdown("---")
        st.subheader("🎨 Template Configuration")
        
        with st.expander("Template Details", expanded=True):
            # Load template values from example if available
            if 'loaded_example' in st.session_state and st.session_state.loaded_example['question_type'] == 'template':
                default_stem = st.session_state.loaded_example['template_stem']
                default_formula = st.session_state.loaded_example['formula']
                default_vars = json.dumps(st.session_state.loaded_example['template_vars'], indent=2)
            else:
                default_stem = "What is the derivative of {{coefficient}}x^2?"
                default_formula = "2*coefficient"
                default_vars = json.dumps({"coefficient": [2, 3, 4]}, indent=2)
            
            template_stem = st.text_area(
                "Template Stem",
                value=default_stem,
                height=80,
                help="Use {{variable_name}} for placeholders",
                key="template_stem_input"
            )
            
            formula = st.text_input(
                "Formula",
                value=default_formula,
                help="Python formula using template variables",
                key="formula_input"
            )
            
            st.info("💡 Example: If template is '{{a}}x^2' and formula is 'a**2', values will be substituted.")
        
        with st.expander("Template Variables", expanded=True):
            st.write("Define variables and their possible values:")
            var_input = st.text_area(
                "Variables JSON",
                value=default_vars,
                height=200,
                key="var_input"
            )
            try:
                parsed_vars = json.loads(var_input)
                st.success(f"✅ Valid JSON with {len(parsed_vars)} variable(s)")
                for var, values in parsed_vars.items():
                    st.caption(f"{var}: {values}")
            except:
                st.error("❌ Invalid JSON format")
    
    elif question_type == "scenario":
        st.markdown("---")
        st.subheader("🌍 Scenario Settings")
        
        # Load scenario domains from example if available
        if 'loaded_example' in st.session_state and st.session_state.loaded_example['question_type'] == 'scenario':
            default_domains = st.session_state.loaded_example.get('scenerio_domains', ['finance'])
        else:
            default_domains = ['finance', 'education']
        
        scenerio_domains = st.multiselect(
            "Select Domains",
            ["hospital", "education", "finance", "technology", "business", "science", "sports"],
            default=default_domains,
            help="Context domains for scenario-based questions",
            key="scenario_domains_input"
        )
        
        if scenerio_domains:
            st.info(f"🌐 Questions will be contextualized in: {', '.join(scenerio_domains)}")
    
    else:  # paraphrase
        st.markdown("---")
        with st.expander("Paraphrase Options"):
            st.info("🔤 The system will automatically generate paraphrased versions of your question.")
            col1, col2 = st.columns(2)
            with col1:
                preserve_terms = st.checkbox("Preserve technical terms", value=True)
                change_syntax = st.checkbox("Change sentence structure", value=True)
            with col2:
                simplify = st.checkbox("Simplify language", value=False)
                add_context = st.checkbox("Add context", value=False)

with tab2:
    st.markdown('<h2 class="header-text">⚡ Generate Questions</h2>', unsafe_allow_html=True)
    
    # Example Preview Section
    if 'loaded_example' in st.session_state:
        example = st.session_state.loaded_example
        st.markdown("### 🎯 Loaded Example Preview")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Example", example['name'])
            st.metric("Type", example['question_type'].title())
        with col2:
            st.metric("Variants", example['num_variants'])
            st.metric("Distractors", "Yes" if example['generate_distractors'] else "No")
        
        with st.expander("View Example Details"):
            st.write("**Question:**", example['core_question'])
            st.write("**Answer:**", example['answer'])
            st.write("**Tags:**", example['concept_tags'])
            st.write("**Difficulty:**", example['difficulty'])
    
    # Clear Example Button
    if 'loaded_example' in st.session_state:
        if st.button("🗑️ Clear Example", type="secondary"):
            del st.session_state.loaded_example
            st.rerun()
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        generate_btn = st.button(
            "🚀 Generate Questions",
            type="primary",
            use_container_width=True,
            key="generate_button"
        )
    
    if generate_btn:
        # Prepare payload
        payload = {
            "question_id": question_id,
            "base_stem": core_question,
            "base_answer": answer,
            "difficulty": difficulty,
            "concept_tags": concept_tags.split("|") if concept_tags else [],
            
            "questions_metadata": {
                "is_template": question_type == "template",
                "template_config": None
            },
            
            "generation_config": {
                "transformations": [question_type],
                "variants": num_variants,
                "scenerio_domains": scenerio_domains if question_type == "scenario" else None,
                "generate_distractors": generate_distractors
            }
        }
        
        # Add template config if needed
        if question_type == "template":
            try:
                template_config = {
                    "template_stem": template_stem,
                    "variables": json.loads(var_input),
                    "formula": formula
                }
                payload["questions_metadata"]["template_config"] = template_config
                
                # Show template preview
                with st.expander("🔍 Template Preview"):
                    st.json(template_config)
                    
            except Exception as e:
                st.error(f"❌ Invalid template configuration: {str(e)}")
                st.stop()
        
        # Display payload preview
        with st.expander("📦 Payload Preview"):
            st.json(payload)
        
        # Make API call
        with st.spinner("✨ Generating magic questions..."):
            try:
                response = requests.post(API_URL, json=payload, timeout=60)
                
                if response.status_code == 200:
                    st.session_state['generated_data'] = response.json()
                    st.session_state['last_payload'] = payload
                    st.success("✅ Generation Complete!")
                    st.balloons()
                    
                    # Auto-switch to output tab
                    st.rerun()
                    
                else:
                    st.error(f"❌ API Error: {response.status_code}")
                    st.json(response.json())
                    st.stop()
                    
            except requests.exceptions.ConnectionError:
                st.error("🔌 Cannot connect to API. Make sure the server is running at http://localhost:8000")
                st.stop()
            except Exception as e:
                st.error(f"⚠️ Unexpected error: {str(e)}")
                st.stop()

with tab3:
    st.markdown('<h2 class="header-text">📊 Generated Questions</h2>', unsafe_allow_html=True)
    
    if 'generated_data' not in st.session_state:
        st.info("👈 Go to the 'Generate' tab and create some questions first!")
        st.markdown("### Or try one of these quick examples:")
        
        # Show example cards
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="example-card" onclick="window.location.reload()">
                <h4>🧮 Math Template</h4>
                <p>Derivative calculations with variables</p>
                <small>Click to load example</small>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown("""
            <div class="example-card" onclick="window.location.reload()">
                <h4>🔬 Science Paraphrase</h4>
                <p>Physics questions in different phrasings</p>
                <small>Click to load example</small>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            st.markdown("""
            <div class="example-card" onclick="window.location.reload()">
                <h4>💰 Finance Scenario</h4>
                <p>Contextual finance problems</p>
                <small>Click to load example</small>
            </div>
            """, unsafe_allow_html=True)
        
    else:
        data = st.session_state['generated_data']
        
        # Summary Statistics
        st.markdown("### 📈 Generation Summary")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Variants Generated", len(data.get("variants", [])))
        with col2:
            st.metric("Question Type", question_type.title())
        with col3:
            st.metric("Difficulty", difficulty.title())
        with col4:
            has_distractors = any("distractors" in v for v in data.get("variants", []))
            st.metric("Distractors", "✅" if has_distractors else "❌")
        
        st.markdown("---")
        
        # Display each variant
        for idx, variant in enumerate(data.get("variants", []), 1):
            with st.container():
                st.markdown(f"### Variant #{idx}")
                
                # Question Card
                with st.container():
                    st.markdown(f'<div class="question-card"><h4>Question</h4><p>{variant["stem"]}</p></div>', unsafe_allow_html=True)
                
                # Answer and Distractors
                col1, col2 = st.columns(2)
                
                with col1:
                    # Answer Card
                    answer_text = variant["answer"]
                    if isinstance(answer_text, list):
                        answer_text = ", ".join(map(str, answer_text))
                    st.markdown(f'<div class="answer-card"><h4>✅ Correct Answer</h4><p>{answer_text}</p></div>', unsafe_allow_html=True)
                
                with col2:
                    # Distractors Card
                    if variant.get("distractors"):
                        st.markdown('<h4>❌ Distractors</h4>', unsafe_allow_html=True)
                        for distractor in variant["distractors"]:
                            st.markdown(f'<div class="distractor-card"><p>{distractor}</p></div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div style="padding: 20px; background: #f0f0f0; border-radius: 10px;"><h4>No Distractors</h4><p>Distractor generation was disabled</p></div>', unsafe_allow_html=True)
                
                # Metadata
                with st.expander("View Details", expanded=False):
                    col_meta1, col_meta2 = st.columns(2)
                    with col_meta1:
                        st.write("**ID:**", variant.get("question_id", "N/A"))
                        st.write("**Difficulty:**", variant.get("difficulty", "N/A"))
                    with col_meta2:
                        tags = variant.get("concept_tags", [])
                        st.write("**Tags:**", ", ".join(tags) if tags else "N/A")
                        st.write("**Type:**", variant.get("type", question_type))
                
                st.markdown("---")
        
        # Raw JSON Download
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                label="📥 Download JSON",
                data=json.dumps(data, indent=2),
                file_name=f"questions_{question_type}.json",
                mime="application/json",
                use_container_width=True
            )
        with col2:
            if st.button("🔄 Generate More", use_container_width=True):
                # Use last payload to generate again
                if 'last_payload' in st.session_state:
                    with st.spinner("Generating new variants..."):
                        response = requests.post(API_URL, json=st.session_state['last_payload'], timeout=60)
                        if response.status_code == 200:
                            st.session_state['generated_data'] = response.json()
                            st.rerun()
        
        # Raw data view
        with st.expander("📋 View Raw Response"):
            st.json(data)

# -------------------------------
# Footer
# -------------------------------
st.markdown("---")
footer_col1, footer_col2, footer_col3 = st.columns(3)
with footer_col1:
    st.caption("QPool Generator v1.0")
with footer_col2:
    st.caption("Powered by FastAPI")
with footer_col3:
    st.caption("Made with ❤️")

# JavaScript for example card clicks (optional)
st.markdown("""
<script>
    // Add click handlers to example cards
    document.querySelectorAll('.example-card').forEach(card => {
        card.style.cursor = 'pointer';
        card.addEventListener('click', function() {
            window.location.href = window.location.pathname + '?example=' + this.dataset.example;
        });
    });
</script>
""", unsafe_allow_html=True)