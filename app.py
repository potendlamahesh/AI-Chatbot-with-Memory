"""
AI Chatbot with Memory & Document Q&A
Uses Groq API (llama-3.3-70b) with full conversation history and document context
"""

import streamlit as st
import os
import json
import time
from datetime import datetime
from groq import Groq
import PyPDF2
import docx
import io


st.set_page_config(
    page_title="NeuralChat",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg: #0a0a0f;
    --surface: #13131a;
    --surface2: #1c1c28;
    --border: #2a2a3a;
    --accent: #7c3aed;
    --accent2: #a78bfa;
    --accent-glow: rgba(124, 58, 237, 0.3);
    --text: #e2e8f0;
    --muted: #94a3b8;
    --user-bg: #1e1b4b;
    --ai-bg: #13131a;
    --success: #10b981;
    --warning: #f59e0b;
}

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* Main app container */
.main .block-container {
    padding: 0 !important;
    max-width: 100% !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] > div {
    padding: 1.5rem 1rem;
}

/* Title */
.app-title {
    font-size: 1.6rem;
    font-weight: 700;
    background: linear-gradient(135deg, #a78bfa, #7c3aed, #6366f1);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
    margin-bottom: 0.2rem;
}
.app-subtitle {
    font-size: 0.75rem;
    color: var(--muted);
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 1.5rem;
}

/* Sidebar sections */
.sidebar-section {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 1rem;
}
.sidebar-label {
    font-size: 0.7rem;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.6rem;
    font-weight: 600;
}

/* Stats */
.stat-row {
    display: flex;
    justify-content: space-between;
    margin-top: 0.5rem;
}
.stat-item {
    text-align: center;
    flex: 1;
}
.stat-value {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--accent2);
    font-family: 'JetBrains Mono', monospace;
}
.stat-label {
    font-size: 0.65rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* Doc badge */
.doc-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: rgba(124,58,237,0.15);
    border: 1px solid rgba(124,58,237,0.4);
    border-radius: 6px;
    padding: 0.3rem 0.6rem;
    font-size: 0.75rem;
    color: var(--accent2);
    margin: 0.2rem 0;
    word-break: break-all;
}

/* Chat area */
.chat-container {
    display: flex;
    flex-direction: column;
    height: calc(100vh - 140px);
    overflow-y: auto;
    padding: 1.5rem 2rem;
    gap: 1rem;
}

/* Messages */
.msg-wrapper {
    display: flex;
    gap: 0.8rem;
    max-width: 800px;
    animation: fadeSlideIn 0.3s ease;
}
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
.msg-wrapper.user { margin-left: auto; flex-direction: row-reverse; }
.msg-wrapper.assistant { margin-right: auto; }

.avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
    margin-top: 2px;
}
.avatar.user   { background: linear-gradient(135deg, #7c3aed, #6366f1); }
.avatar.ai     { background: linear-gradient(135deg, #1e1b4b, #2d2b55); border: 1px solid var(--border); }

.bubble {
    padding: 0.75rem 1rem;
    border-radius: 14px;
    font-size: 0.92rem;
    line-height: 1.65;
    max-width: 680px;
}
.bubble.user {
    background: var(--user-bg);
    border: 1px solid rgba(124,58,237,0.3);
    border-top-right-radius: 4px;
    color: #ddd6fe;
}
.bubble.assistant {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top-left-radius: 4px;
}

.msg-meta {
    font-size: 0.65rem;
    color: var(--muted);
    margin-top: 0.3rem;
    font-family: 'JetBrains Mono', monospace;
}

/* Thinking indicator */
.thinking {
    display: flex;
    gap: 4px;
    align-items: center;
    padding: 0.6rem 0.8rem;
}
.thinking span {
    width: 6px; height: 6px;
    background: var(--accent2);
    border-radius: 50%;
    animation: bounce 1.2s infinite;
}
.thinking span:nth-child(2) { animation-delay: 0.2s; }
.thinking span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
    0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
    40%            { transform: scale(1.0); opacity: 1; }
}

/* Input area */
.stTextArea textarea {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.92rem !important;
    resize: none !important;
}
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-glow) !important;
}

/* Buttons */
.stButton button {
    background: linear-gradient(135deg, #7c3aed, #6366f1) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px !important;
    transition: all 0.2s ease !important;
}
.stButton button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px var(--accent-glow) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: var(--surface2) !important;
    border: 1px dashed var(--border) !important;
    border-radius: 10px !important;
}

/* Selectbox */
.stSelectbox > div > div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
}

/* Slider */
.stSlider .st-bq { background: var(--accent) !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* Welcome screen */
.welcome {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 60vh;
    text-align: center;
    gap: 1rem;
}
.welcome-icon {
    font-size: 4rem;
    filter: drop-shadow(0 0 20px rgba(124,58,237,0.5));
}
.welcome-title {
    font-size: 1.8rem;
    font-weight: 700;
    color: var(--text);
}
.welcome-desc {
    color: var(--muted);
    max-width: 400px;
    line-height: 1.6;
    font-size: 0.9rem;
}
.feature-chips {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    justify-content: center;
    margin-top: 0.5rem;
}
.chip {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 0.3rem 0.8rem;
    font-size: 0.78rem;
    color: var(--muted);
}

/* Divider */
.hline {
    border: none;
    border-top: 1px solid var(--border);
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

# ─── Document Helpers ─────────────────────────────────────────────────────────
def extract_text_from_pdf(file_bytes):
    reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()

def extract_text_from_docx(file_bytes):
    doc = docx.Document(io.BytesIO(file_bytes))
    return "\n".join([p.text for p in doc.paragraphs if p.text]).strip()

def extract_text_from_txt(file_bytes):
    return file_bytes.decode("utf-8", errors="replace").strip()

def process_uploaded_file(uploaded_file):
    file_bytes = uploaded_file.read()
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif name.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    elif name.endswith(".txt"):
        return extract_text_from_txt(file_bytes)
    else:
        return None

# ─── Session State Init ───────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "documents" not in st.session_state:
    st.session_state.documents = {}   # name -> text
if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0
if "session_start" not in st.session_state:
    st.session_state.session_start = datetime.now().strftime("%H:%M")

# ─── Groq Client ─────────────────────────────────────────────────────────────
GROQ_API_KEY = os.environ.get("..............")

@st.cache_resource
def get_client():
    return Groq(api_key=GROQ_API_KEY)

def build_system_prompt():
    base = (
        "You are NeuralChat, an intelligent AI assistant with a sharp, helpful personality. "
        "You maintain full conversation context across all messages. "
        "When answering, be concise yet thorough. Use markdown formatting for code blocks, lists, and emphasis. "
        "If asked about uploaded documents, use their content to give accurate, cited answers."
    )
    if st.session_state.documents:
        docs_context = "\n\n".join(
            f"### Document: {name}\n{text[:6000]}"
            for name, text in st.session_state.documents.items()
        )
        base += f"\n\n---\n## Uploaded Documents (use these to answer document questions):\n{docs_context}"
    return base

def chat_with_groq(user_message, model, temperature, max_tokens):
    client = get_client()

    # Build message history for API
    api_messages = []
    for msg in st.session_state.messages:
        api_messages.append({"role": msg["role"], "content": msg["content"]})
    api_messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model=model,
        messages=api_messages,
        temperature=temperature,
        max_tokens=max_tokens,
        system=build_system_prompt(),
    )
    reply = response.choices[0].message.content
    tokens = response.usage.total_tokens if response.usage else 0
    return reply, tokens

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="app-title">🧠 NeuralChat</div>', unsafe_allow_html=True)
    st.markdown('<div class="app-subtitle">AI · Memory · Documents</div>', unsafe_allow_html=True)

    # Stats
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Session Stats</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="stat-row">
        <div class="stat-item">
            <div class="stat-value">{len(st.session_state.messages)}</div>
            <div class="stat-label">Messages</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{len(st.session_state.documents)}</div>
            <div class="stat-label">Docs</div>
        </div>
        <div class="stat-item">
            <div class="stat-value">{st.session_state.total_tokens // 1000}K</div>
            <div class="stat-label">Tokens</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Model settings
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Model Settings</div>', unsafe_allow_html=True)
    model = st.selectbox("Model", [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "mixtral-8x7b-32768",
        "gemma2-9b-it",
    ], label_visibility="collapsed")
    temperature = st.slider("Temperature", 0.0, 1.5, 0.7, 0.05)
    max_tokens = st.slider("Max Tokens", 256, 4096, 1024, 128)
    st.markdown('</div>', unsafe_allow_html=True)

    # Document upload
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">📄 Document Q&A</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )
    if uploaded:
        for f in uploaded:
            if f.name not in st.session_state.documents:
                text = process_uploaded_file(f)
                if text:
                    st.session_state.documents[f.name] = text
                    st.success(f"✓ {f.name}")

    if st.session_state.documents:
        for doc_name in st.session_state.documents:
            st.markdown(f'<div class="doc-badge">📎 {doc_name}</div>', unsafe_allow_html=True)
        if st.button("🗑 Clear Docs", use_container_width=True):
            st.session_state.documents = {}
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # Memory controls
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">💾 Memory</div>', unsafe_allow_html=True)
    if st.button("🔄 New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_tokens = 0
        st.rerun()

    if st.session_state.messages:
        history_json = json.dumps(st.session_state.messages, indent=2)
        st.download_button(
            "⬇ Export History",
            data=history_json,
            file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json",
            use_container_width=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<div style="color: var(--muted); font-size:0.68rem; text-align:center; margin-top:1rem;">Session started {st.session_state.session_start} · Powered by Groq</div>', unsafe_allow_html=True)

# ─── Main Chat Area ───────────────────────────────────────────────────────────
chat_area = st.container()

with chat_area:
    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome">
            <div class="welcome-icon">🧠</div>
            <div class="welcome-title">NeuralChat is ready</div>
            <div class="welcome-desc">
                Ask me anything — I remember our entire conversation.
                Upload documents for intelligent Q&A.
            </div>
            <div class="feature-chips">
                <span class="chip">🔗 Full Memory</span>
                <span class="chip">📄 Document Q&A</span>
                <span class="chip">⚡ Groq Fast API</span>
                <span class="chip">💾 Export History</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state.messages:
            role = msg["role"]
            content = msg["content"]
            ts = msg.get("timestamp", "")
            if role == "user":
                st.markdown(f"""
                <div class="msg-wrapper user">
                    <div class="avatar user">👤</div>
                    <div>
                        <div class="bubble user">{content}</div>
                        <div class="msg-meta" style="text-align:right">{ts}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="msg-wrapper assistant">
                    <div class="avatar ai">🧠</div>
                    <div>
                        <div class="bubble assistant">{content}</div>
                        <div class="msg-meta">{ts} · {msg.get("model","")}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

# ─── Input Area ───────────────────────────────────────────────────────────────
st.markdown("<hr style='border:none;border-top:1px solid #2a2a3a;margin:0'>", unsafe_allow_html=True)

col1, col2 = st.columns([6, 1])
with col1:
    user_input = st.text_area(
        "Message",
        placeholder="Ask anything... (Shift+Enter for new line)",
        height=80,
        label_visibility="collapsed",
        key="user_input"
    )
with col2:
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    send = st.button("Send →", use_container_width=True)

# Quick prompts
qp_cols = st.columns(4)
quick_prompts = [
    "Summarize the uploaded doc",
    "Explain the key concepts",
    "List the main points",
    "Generate a quiz from the doc",
]
for i, (col, prompt) in enumerate(zip(qp_cols, quick_prompts)):
    with col:
        if st.button(prompt, key=f"qp_{i}", use_container_width=True):
            user_input = prompt
            send = True

# ─── Send Logic ───────────────────────────────────────────────────────────────
if send and user_input and user_input.strip():
    ts = datetime.now().strftime("%H:%M")

    # Store user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input.strip(),
        "timestamp": ts,
    })

    # Get AI response
    with st.spinner(""):
        try:
            reply, tokens = chat_with_groq(
                user_input.strip(), model, temperature, max_tokens
            )
            st.session_state.total_tokens += tokens
            st.session_state.messages.append({
                "role": "assistant",
                "content": reply,
                "timestamp": datetime.now().strftime("%H:%M"),
                "model": model.split("-")[0],
            })
        except Exception as e:
            st.error(f"API Error: {e}")

    st.rerun()
