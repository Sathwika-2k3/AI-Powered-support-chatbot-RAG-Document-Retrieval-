from PyPDF2 import PdfReader
import os

# =========================
# FIX 3: PATH RESOLUTION
# =========================
def resolve_path(file_path):
    # If already absolute, use it
    if os.path.isabs(file_path):
        return file_path

    # FIX: map frontend folder correctly
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    fixed_path = os.path.join(base_dir, "frontend", file_path)

    return fixed_path


# =========================
# PDF LOADER
# =========================
def load_pdf(file_path):
    file_path = resolve_path(file_path)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found at: {file_path}")

    reader = PdfReader(file_path)

    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# =========================
# CHUNKING
# =========================
def chunk_text(text, chunk_size=500):
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]


# =========================
# MAIN INGEST FUNCTION
# =========================
def ingest_document(file_path, vector_store, client):

    text = load_pdf(file_path)

    chunks = chunk_text(text)

    for chunk in chunks:

        embedding = get_embedding(chunk, client)

        # FIX 4 APPLIES HERE (ORDER FIX BELOW)
        vector_store.add(embedding, chunk)

    return len(chunks)


# =========================
# EMBEDDING FUNCTION
# =========================
def get_embedding(text, client):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )

    return response.data[0].embedding