from __future__ import annotations

import json
from pathlib import Path

from shelfsense.models import Book


DEFAULT_DATASET_PATH = Path(__file__).resolve().parent.parent / "data" / "books.json"


def load_books(path: Path = DEFAULT_DATASET_PATH) -> list[Book]:
    with path.open("r", encoding="utf-8") as file:
        raw_books = json.load(file)
    return [Book.model_validate(book) for book in raw_books]


def normalize_text(value: str) -> str:
    return " ".join(value.casefold().strip().split())


def find_books_by_title(books: list[Book], titles: list[str]) -> list[Book]:
    wanted = {normalize_text(title) for title in titles}
    return [book for book in books if normalize_text(book.title) in wanted]


def search_books(books: list[Book], query: str, limit: int = 10) -> list[Book]:
    normalized_query = normalize_text(query)
    if not normalized_query:
        return books[:limit]

    scored: list[tuple[int, Book]] = []
    query_terms = set(normalized_query.split())
    for book in books:
        haystack = normalize_text(
            " ".join(
                [
                    book.title,
                    book.author,
                    " ".join(book.genres),
                    " ".join(book.themes),
                    " ".join(book.moods),
                    book.description,
                ]
            )
        )
        score = sum(1 for term in query_terms if term in haystack)
        if normalized_query in haystack:
            score += 5
        if score:
            scored.append((score, book))

    return [book for _, book in sorted(scored, key=lambda item: item[0], reverse=True)[:limit]]
