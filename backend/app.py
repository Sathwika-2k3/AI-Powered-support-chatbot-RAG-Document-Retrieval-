from flask import Flask, request, jsonify
from dotenv import load_dotenv
import os

# =========================
# LOAD ENV FIRST
# =========================
load_dotenv()

# =========================
# OPENAI CLIENT
# =========================
from openai import OpenAI

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

client = OpenAI(api_key=api_key)

# =========================
# IMPORTS (AFTER CLIENT SETUP)
# =========================
from ingest import ingest_document
from vector_store import VectorStore
from rag_pipeline import answer_question   # 🔥 FIX MISSING IMPORT
from db import init_db, load_chat_history

init_db() 
# =========================
# APP INIT
# =========================
app = Flask(__name__)
vector_store = VectorStore()

# =========================
# UPLOAD ENDPOINT
# =========================
@app.route("/upload", methods=["POST"])
def upload():
    file_path = request.json["file_path"]

    count = ingest_document(file_path, vector_store, client)

    return jsonify({
        "message": "Indexed successfully",
        "chunks": count
    })

# =========================
# CHAT ENDPOINT
# =========================



@app.route("/chat", methods=["POST"])
def chat():
    try:
        user_input = request.json["message"]

        answer = answer_question(user_input, vector_store, client)

        return jsonify({"response": answer})

    except Exception as e:
        print("CHAT ERROR:", e)
        return jsonify({"error": str(e)}), 500

# =========================
# HISTORY ENDPOINT
# =========================

    
@app.route("/history", methods=["GET"])
def history():
    return jsonify(load_chat_history())

# =========================cd b 
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False, port=5000)