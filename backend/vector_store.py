import faiss
import numpy as np

class VectorStore:
    def __init__(self, dim=1536):
        self.dim = dim
        self.index = faiss.IndexFlatL2(dim)
        self.texts = []

    # =========================
    # ADD VECTORS
    # =========================
    def add(self, embedding, text):
        embedding = np.array(embedding, dtype="float32")

        # ensure correct shape: (1, dim)
        if embedding.ndim == 1:
            embedding = embedding.reshape(1, -1)

        # safety check
        if embedding.shape[1] != self.dim:
            raise ValueError(f"Embedding dim mismatch: expected {self.dim}, got {embedding.shape[1]}")

        self.index.add(embedding)
        self.texts.append(text)

    # =========================
    # SEARCH VECTORS
    # =========================
    def search(self, query_embedding, k=3):

        if len(self.texts) == 0:
            return []

        query_embedding = np.array(query_embedding, dtype="float32").reshape(1, -1)

        D, I = self.index.search(query_embedding, k)

        results = []
        for i in I[0]:
            if 0 <= i < len(self.texts):
                results.append(self.texts[i])

        return results