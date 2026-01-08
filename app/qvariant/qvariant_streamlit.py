import streamlit as st
from qvariant_engine import generate_qvariant_unfamiliar_context
from q_variant_mcq_engine import generate_qvariant_mcq

st.set_page_config(page_title="Q-Variant Generator", layout="centered")
st.title("🧠 Question Generator")

# Initialize session state
if 'generated_content' not in st.session_state:
    st.session_state.generated_content = []

# Step 1: Topic input
st.subheader("📝 Enter Topic")
topic = st.text_input(
    "Describe the technical scenario:",
    placeholder="e.g., Linear regression with outlier data points",
    label_visibility="collapsed"
)

if topic:
    # Step 2: Choose question type
    st.subheader("🎯 What do you want to generate?")
    
    col1, col2 = st.columns(2)
    with col1:
        generate_scenario = st.button("📋 Scenario Question Only", use_container_width=True)
    with col2:
        generate_mcq = st.button("❓ Question with MCQ", use_container_width=True)
    
    # Generate scenario question
    if generate_scenario:
        with st.spinner("Generating scenario question..."):
            try:
                questions = generate_qvariant_unfamiliar_context(topic, n_variants=1)
                if questions:
                    # Store in session
                    st.session_state.generated_content.append({
                        "topic": topic,
                        "question": questions[0],
                        "type": "scenario",
                        "answer": None  # Scenario questions don't have predefined answers
                    })
                    
                    # Display
                    st.success("✅ Generated!")
                    st.markdown("---")
                    st.subheader("📋 Scenario Question")
                    st.markdown(f"**Topic:** `{topic}`")
                    st.markdown("**Question:**")
                    st.info(questions[0])
                    st.markdown("*💡 This is a scenario-based question for discussion.*")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    # Generate question with MCQ
    elif generate_mcq:
        with st.spinner("Generating question with MCQ..."):
            try:
                mcqs = generate_qvariant_mcq(topic, n_variants=1)
                if mcqs:
                    mcq = mcqs[0]
                    
                    # Store in session
                    st.session_state.generated_content.append({
                        "topic": topic,
                        "question": mcq['question'],
                        "type": "mcq",
                        "options": [mcq['correct_answer']['text']] + [d['text'] for d in mcq['distractors']],
                        "correct_answer": mcq['correct_answer']['text'],
                        "distractor_info": mcq['distractors']
                    })
                    
                    # Display
                    st.success("✅ Generated!")
                    st.markdown("---")
                    st.subheader("❓ Question with Multiple Choice")
                    st.markdown(f"**Topic:** `{topic}`")
                    st.markdown("**Question:**")
                    st.warning(mcq['question'])
                    
                    # Show options and answer
                    st.markdown("---")
                    st.subheader("📋 Options")
                    
                    # Display all options
                    for i, option in enumerate(st.session_state.generated_content[-1]['options'], 1):
                        st.markdown(f"**Option {i}:** {option}")
                    
                    st.markdown("---")
                    st.subheader("✅ Answer")
                    st.success(f"**Correct Answer:** {mcq['correct_answer']['text']}")
                    
                    # Show why wrong options are wrong
                    with st.expander("📖 Why other options are incorrect"):
                        for i, distractor in enumerate(mcq['distractors'], 1):
                            st.markdown(f"**Option {i+1}:** {distractor['text']}")
                            st.caption(f"*Misconception: {distractor['misconception']}*")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Show history if exists
if st.session_state.generated_content:
    st.markdown("---")
    st.subheader("📚 Generation History")
    
    for idx, item in enumerate(reversed(st.session_state.generated_content), 1):
        with st.expander(f"Item {idx}: {item['topic'][:50]}...", expanded=False):
            st.markdown(f"**Topic:** `{item['topic']}`")
            st.markdown("**Question:**")
            
            if item['type'] == 'scenario':
                st.info(item['question'])
                st.caption("Type: Scenario Question")
            else:
                st.warning(item['question'])
                st.markdown("**Answer:**")
                st.success(item['correct_answer'])
                st.caption("Type: MCQ with Answer")

# Clear button
if st.session_state.generated_content:
    if st.button("🗑️ Clear History", type="secondary"):
        st.session_state.generated_content = []
        st.rerun()

st.markdown("---")
st.caption("💡 Direct LLM function calls | No APIs | No files")