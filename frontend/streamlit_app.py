import streamlit as st
import requests
import os
import time

st.title("📚 AI Support Chatbot (RAG + Document Upload)")

# =========================
# 📜 LOAD CHAT HISTORY
# =========================
if "loaded" not in st.session_state:
    try:
        res = requests.get("http://127.0.0.1:5000/history")

        if res.status_code == 200:
            st.session_state.chat = res.json()
        else:
            st.session_state.chat = []

    except:
        st.session_state.chat = []

    st.session_state.loaded = True


# =========================
# 💬 DISPLAY CHAT HISTORY
# =========================
for role, msg in st.session_state.chat:
    if role == "user":
        st.markdown(f"🧑 {msg}")
    else:
        st.markdown(f"🤖 {msg}")


# =========================
# 📂 DOCUMENT UPLOAD SECTION
# =========================
st.sidebar.header("📁 Upload Knowledge Documents")

uploaded_file = st.sidebar.file_uploader(
    "Upload PDF file",
    type=["pdf"],
    key="file_uploader_main"
)

if uploaded_file is not None:

    # ✅ FIXED ABSOLUTE PATH
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    file_path = os.path.join(
        BASE_DIR,
        "frontend",
        "data",
        "raw_docs",
        uploaded_file.name
    )

    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

        


    print("Saved file at:", file_path)  # debug

    # =========================
    # 📊 PROGRESS BAR
    # =========================
    progress = st.sidebar.progress(0)
    status = st.sidebar.empty()

    try:
        status.text("📄 Reading document...")
        progress.progress(20)
        time.sleep(0.3)

        status.text("✂️ Chunking text...")
        progress.progress(40)
        time.sleep(0.3)

        status.text("🧠 Creating embeddings...")
        progress.progress(70)

        res = requests.post(
            "http://127.0.0.1:5000/upload",
            json={"file_path": file_path}   # ✅ correct path sent
        )

        progress.progress(100)

        if res.status_code == 200:
            status.text("✅ Indexing complete!")
            st.sidebar.success("Document indexed successfully")
        else:
            status.text("❌ Indexing failed")
            st.sidebar.error(res.text)

    except Exception as e:
        st.sidebar.error(f"Upload error: {e}")


# =========================
# 💬 CHAT INPUT
# =========================
user_input = st.chat_input("Ask something...", key="chat_input_main")

if user_input:
    st.markdown(f"🧑 {user_input}")

    try:
        res = requests.post(
            "http://127.0.0.1:5000/chat",
            json={"message": user_input}
        )

        if res.status_code == 200:
            reply = res.json().get("response", "No response")
        else:
            reply = "Error from backend"

    except Exception as e:
        reply = f"Backend error: {e}"

    st.markdown(f"🤖 {reply}")