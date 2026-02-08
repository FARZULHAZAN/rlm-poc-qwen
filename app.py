import streamlit as st
import pypdf
import uuid
import os
from src.core.db import init_session_db, process_and_index, save_chat_message, load_chat_history, get_db_path, SESSIONS_DIR
from src.core.agent import run_agent

st.set_page_config(page_title="RLM Multi-Session", layout="wide")

# --- SESSION LOGIC ---
if "session_id" not in st.session_state:
    # Start with a default session
    st.session_state.session_id = str(uuid.uuid4())[:8]
    st.session_state.messages = []
    init_session_db(st.session_state.session_id)

def start_new_session():
    """Reset state and generate new ID"""
    new_id = str(uuid.uuid4())[:8]
    st.session_state.session_id = new_id
    st.session_state.messages = [] # Clear RAM chat
    init_session_db(new_id) # Create new DB file
    st.rerun()

def load_session(selected_id):
    """Load old chat from DB"""
    st.session_state.session_id = selected_id
    st.session_state.messages = load_chat_history(selected_id)
    st.rerun()

# --- SIDEBAR ---
with st.sidebar:
    st.title(f"🆔 Session: {st.session_state.session_id}")
    
    # 1. New Session Button
    if st.button("➕ Start New Session", type="primary"):
        start_new_session()

    st.divider()

    # 2. History / Load Old Session
    # List all .db files in sessions/ folder
    files = [f for f in os.listdir(SESSIONS_DIR) if f.endswith(".db")]
    existing_sessions = [f.replace("session_", "").replace(".db", "") for f in files]
    
    if existing_sessions:
        selected_session = st.selectbox(
            "📂 Load Previous Session", 
            existing_sessions, 
            index=None,
            placeholder="Select a session..."
        )
        if selected_session and selected_session != st.session_state.session_id:
            load_session(selected_session)

    st.divider()
    
    # 3. Upload File (Specific to CURRENT Session)
    uploaded_file = st.file_uploader("📄 Upload to THIS Session", type=["pdf", "txt"])
    if uploaded_file and st.button("Index File"):
        with st.spinner("Indexing..."):
            text = ""
            if uploaded_file.name.endswith(".pdf"):
                reader = pypdf.PdfReader(uploaded_file)
                for page in reader.pages:
                    text += page.extract_text() + "\n\n"
            else:
                text = uploaded_file.read().decode("utf-8")
            
            # Pass session_id to indexer
            count = process_and_index(st.session_state.session_id, uploaded_file.name, text)
            st.success(f"Indexed {count} chunks into Session {st.session_state.session_id}!")

# --- CHAT AREA ---
st.title("🧠 RLM Agent")

# Display History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat Input
if prompt := st.chat_input("Ask about the uploaded documents..."):
    # 1. Save User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    save_chat_message(st.session_state.session_id, "user", prompt) # <--- Save to DB
    
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Run Agent
    current_db_path = get_db_path(st.session_state.session_id)
    
    with st.chat_message("assistant"):
        with st.status("Thinking...", expanded=True):
            # Pass the specific DB path to the agent
            final_ans, steps = run_agent(prompt, current_db_path) 
            for step in steps:
                st.markdown(step)
                st.divider()
        
        st.markdown(final_ans)
        
        # 3. Save Assistant Message
        st.session_state.messages.append({"role": "assistant", "content": final_ans})
        save_chat_message(st.session_state.session_id, "assistant", final_ans) # <--- Save to DB