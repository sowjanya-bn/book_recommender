from __future__ import annotations

import json
from pathlib import Path

from shelfsense.embeddings import HashingEmbedder, cosine_similarity
from shelfsense.models import Book


DEFAULT_INDEX_PATH = Path(__file__).resolve().parent.parent / "data" / "index.json"


class LocalVectorStore:
    def __init__(
        self,
        books: list[Book],
        embedder: HashingEmbedder | None = None,
        index_path: Path = DEFAULT_INDEX_PATH,
    ) -> None:
        self.books = books
        self.embedder = embedder or HashingEmbedder()
        self.index_path = index_path
        self._vectors = self._load_or_build_vectors()

    def search(self, query: str, top_k: int = 12) -> list[tuple[Book, float]]:
        query_vector = self.embedder.embed(query)
        scored = [
            (book, cosine_similarity(query_vector, self._vectors[book.id]))
            for book in self.books
        ]
        return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]

    def rebuild(self) -> None:
        self._vectors = self._build_vectors()
        self._save_vectors()

    def _load_or_build_vectors(self) -> dict[str, list[float]]:
        if self.index_path.exists():
            with self.index_path.open("r", encoding="utf-8") as file:
                payload = json.load(file)
            vectors = payload.get("vectors", {})
            if set(vectors) == {book.id for book in self.books}:
                return {book_id: list(vector) for book_id, vector in vectors.items()}

        vectors = self._build_vectors()
        self._save_vectors(vectors)
        return vectors

    def _build_vectors(self) -> dict[str, list[float]]:
        return {book.id: self.embedder.embed(book.searchable_text) for book in self.books}

    def _save_vectors(self, vectors: dict[str, list[float]] | None = None) -> None:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"vectors": vectors or self._vectors}
        with self.index_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file)
