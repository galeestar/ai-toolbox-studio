import os
import streamlit as st
from google import genai

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Nexus AI Studio",
    page_icon="🚀",
    layout="wide"
)

# --- CUSTOM CSS (UPGRADED CARD STYLE & TALLER HISTORY) ---
st.markdown("""
<style>
/* Taller scrollable history box */
.history-container {
    max-height: 580px;
    overflow-y: auto;
    padding-right: 12px;
    margin-top: 16px;
}

/* Softer card background, thicker border, bigger cards */
.qa-card {
    background-color: #F4F7FA;
    border: 2.5px solid #CBD5E1;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.04);
}

/* New vibrant question color */
.qa-question {
    color: #4F46E5;
    font-weight: 700;
    font-size: 1.15rem;
    margin-bottom: 12px;
}

.qa-answer {
    color: #1E293B;
    font-size: 1.02rem;
    line-height: 1.6;
}
</style>
""", unsafe_allow_html=True)

# --- AI CLIENT SETUP ---
def get_ai_response(prompt: str, system_instruction: str = "") -> str:
    api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "⚠️ Missing API Key! Add GEMINI_API_KEY to your Streamlit Cloud Secrets."
    
    try:
        client = genai.Client(api_key=api_key)
        full_prompt = f"{system_instruction}\n\nUser Request: {prompt}" if system_instruction else prompt
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt,
        )
        return response.text
    except Exception as e:
        return f"⚠️ Something went wrong: {e}"

# --- SESSION STATE ---
if "tutor_history" not in st.session_state:
    st.session_state.tutor_history = []

# --- HEADER ---
st.title("🚀 Nexus AI Studio")
st.caption("Your all-in-one workspace for learning, writing, and brainstorming.")

# --- CUSTOM TOOL TITLES (TABS) ---
tab_tutor, tab_writer, tab_ideas = st.tabs([
    "🧠 StudyBuddy Pro",
    "✍️ ContentForge",
    "💡 BrainstormSpark"
])

# ==========================================
# TOOL 1: STUDYBUDDY PRO (NEWEST ON TOP)
# ==========================================
with tab_tutor:
    st.subheader("🧠 StudyBuddy Pro")
    st.write("Ask anything and get clear, step-by-step explanations.")

    question = st.text_input(
        label="What topic are we tackling today?",
        placeholder="e.g., Explain how recursion works with a real-life example..."
    )

    col1, col2 = st.columns([4, 1])
    with col1:
        ask_clicked = st.button("✨ Explain It to Me!", type="primary", use_container_width=True)
    with col2:
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.tutor_history = []
            st.rerun()

    if ask_clicked and question.strip():
        with st.spinner("Thinking through a clear explanation..."):
            answer = get_ai_response(
                question,
                system_instruction="You are a friendly, encouraging tutor. Explain concepts clearly using simple examples."
            )
            st.session_state.tutor_history.append({
                "question": question,
                "answer": answer
            })
            st.rerun()

    # Render history cards with NEWEST ON TOP
    if st.session_state.tutor_history:
        st.markdown('<div class="history-container">', unsafe_allow_html=True)
        for item in reversed(st.session_state.tutor_history):
            st.markdown(f"""
            <div class="qa-card">
                <div class="qa-question">🙋‍♂️ {item['question']}</div>
                <div class="qa-answer">{item['answer']}</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Your Q&A history will show up right here—newest answers at the top!")

# ==========================================
# TOOL 2: CONTENTFORGE
# ==========================================
with tab_writer:
    st.subheader("✍️ ContentForge")
    st.write("Turn rough notes into polished summaries, emails, or posts.")

    raw_text = st.text_area(
        label="Paste your notes or rough draft here:",
        height=180,
        placeholder="Drop in lecture notes, an article, or messy bullet points..."
    )

    tone = st.selectbox(
        label="How should the final version sound?",
        options=["Clear & Concise Summary", "Friendly & Casual", "Professional & Polished", "Bullet-Point Takeaways"]
    )

    if st.button("🪄 Polish My Text", type="primary", use_container_width=True):
        if raw_text.strip():
            with st.spinner("Crafting your content..."):
                result = get_ai_response(
                    raw_text,
                    system_instruction=f"Rewrite or summarize the following text in a {tone} style."
                )
                st.markdown("### ✅ Your Polished Version")
                st.markdown(result)
        else:
            st.warning("Paste some text above first so I have something to work with!")

# ==========================================
# TOOL 3: BRAINSTORMSPARK
# ==========================================
with tab_ideas:
    st.subheader("💡 BrainstormSpark")
    st.write("Beat creative block with fresh project, app, or content ideas.")

    topic = st.text_input(
        label="What are you building or planning?",
        placeholder="e.g., A weekend Python project for beginners, or YouTube video ideas..."
    )

    count = st.slider(
        label="How many ideas should I generate?",
        min_value=3,
        max_value=10,
        value=5
    )

    if st.button("⚡ Spark Some Ideas!", type="primary", use_container_width=True):
        if topic.strip():
            with st.spinner("Brainstorming creative angles..."):
                ideas = get_ai_response(
                    topic,
                    system_instruction=f"Generate {count} creative, actionable, and unique ideas based on the user's topic. Format as a clean numbered list."
                )
                st.markdown("### 🌟 Fresh Ideas")
                st.markdown(ideas)
        else:
            st.warning("Tell me what you're brainstorming about first!")

