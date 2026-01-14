import streamlit as st
import requests

BACKEND_URL = "https://rag-backend-6dqv.onrender.com"

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(
    page_title="PDF Chatbot (RAG)",
    page_icon="📄",
    layout="wide"
)

# -----------------------------
# Header
# -----------------------------
st.markdown(
    """
    <h1 style='text-align: center; color: black; font-family:Arial, sans-serif;'>
        📄 Chat with Your PDF (RAG)
    </h1>
    <p style='text-align: center; color: gray; font-family:Arial, sans-serif; font-size:16px;'>
        Interact with your PDF using AI. Ask questions and get answers along with source pages.
    </p>
    """,
    unsafe_allow_html=True
)

# ---------- Session state ----------
if "uploaded" not in st.session_state:
    st.session_state.uploaded = False

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ---------- PDF Upload ----------
uploaded_file = st.file_uploader(
    "Upload a PDF document",
    type=["pdf"]
)

if uploaded_file and not st.session_state.uploaded:
    with st.spinner("📚 Indexing document..."):
        response = requests.post(
            f"{BACKEND_URL}/upload",
            files={"file": uploaded_file}
        )

    if response.status_code == 200:
        st.success("✅ PDF indexed successfully!")
        st.session_state.uploaded = True
    else:
        st.error("❌ Failed to upload PDF")

# ---------- Chat ----------
if st.session_state.uploaded:
    query = st.text_input(
        "Ask a question from the document",
        placeholder="Type your question here..."
    )

    if st.button("Ask") and query:
        with st.spinner("🤖 Thinking..."):
            res = requests.post(
                f"{BACKEND_URL}/chat",
                json={"query": query}
            )

        if res.status_code == 200:
            data = res.json()
            st.session_state.chat_history.append({
                "question": query,
                "answer": data["answer"],
                "pages": data.get("pages", [])
            })
        else:
            st.error("❌ Error getting response from server")

# ---------- Display Chat History ----------
if st.session_state.chat_history:
    st.markdown("---")
    st.markdown(
        "<h2 style='text-align:center; color:black;'>💬 Conversation</h2>",
        unsafe_allow_html=True
    )

    for chat in reversed(st.session_state.chat_history):
        # Chat box for user
        st.markdown(
            f'''
            <div style="
                background-color:#1f1f1f; 
                color:white;
                padding:12px; 
                border-radius:12px; 
                margin-bottom:5px;
                box-shadow: 2px 2px 5px rgba(0,0,0,0.2);
                font-family:Arial, sans-serif;">
                <strong>🧑 You:</strong> {chat['question']}
            </div>
            ''',
            unsafe_allow_html=True
        )

        # Chat box for bot
        st.markdown(
            f'''
            <div style="
                background-color:#f0f0f0; 
                padding:12px; 
                border-radius:12px; 
                margin-bottom:5px;
                box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
                font-family:Arial, sans-serif;">
                <strong>🤖 Answer:</strong> {chat['answer']}
            </div>
            ''',
            unsafe_allow_html=True
        )

        # Source pages in smaller text
        if chat["pages"]:
            st.markdown(
                f'''
                <div style="
                    color:gray; 
                    font-size:12px; 
                    margin-bottom:15px;
                    font-family:Arial, sans-serif;">
                    📌 Source Pages: {', '.join(map(str, chat['pages']))}
                </div>
                ''',
                unsafe_allow_html=True
            )

    st.markdown("---")
