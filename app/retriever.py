import os
from pathlib import Path

import faiss
from sentence_transformers import SentenceTransformer

from app.models import KBResult


class KnowledgeRetriever:
    def __init__(self, kb_path="knowledge_base"):
        self.kb_path = kb_path
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.documents = []
        self.sources = []
        self.index = None

        self._load_documents()
        self._build_index()

    def _load_documents(self):
        kb_dir = Path(self.kb_path)

        for file in kb_dir.glob("*.md"):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    content = f.read()

                chunks = self._chunk_text(content)

                for chunk in chunks:
                    self.documents.append(chunk)
                    self.sources.append(file.name)

            except Exception:
                continue

    def _chunk_text(self, text, chunk_size=400):
        words = text.split()
        chunks = []

        current = []

        for word in words:
            current.append(word)

            if len(current) >= chunk_size:
                chunks.append(" ".join(current))
                current = []

        if current:
            chunks.append(" ".join(current))

        return chunks

    def _build_index(self):
        if not self.documents:
            return

        embeddings = self.model.encode(self.documents)
        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)

    def search(self, query, top_k=3):
        if self.index is None:
            return []

        query_embedding = self.model.encode([query])
        distances, indices = self.index.search(query_embedding, top_k)

        results = []

        for score, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                results.append(
                    KBResult(
                        source=self.sources[idx],
                        content=self.documents[idx],
                        score=float(score),
                    )
                )

        return results