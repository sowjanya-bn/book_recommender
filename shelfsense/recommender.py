from __future__ import annotations

from shelfsense.dataset import find_books_by_title, load_books, normalize_text
from shelfsense.embeddings import tokenize
from shelfsense.models import Book, Filters, Recommendation, RecommendationRequest
from shelfsense.vector_store import LocalVectorStore


class RecommendationService:
    def __init__(self, books: list[Book] | None = None) -> None:
        self.books = books or load_books()
        self.vector_store = LocalVectorStore(self.books)

    def recommend(self, request: RecommendationRequest) -> list[Recommendation]:
        query = self._build_query(request)
        liked_titles = {normalize_text(title) for title in request.liked_books}
        liked_books = find_books_by_title(self.books, request.liked_books)
        liked_signals = self._liked_signals(liked_books, request.taste_note)
        return self.recommend_from_context(
            query=query,
            liked_titles=liked_titles,
            liked_signals=liked_signals,
            filters=request.filters,
            top_n=request.top_n,
        )

    def recommend_from_context(
        self,
        query: str,
        liked_titles: set[str] | None = None,
        liked_signals: set[str] | None = None,
        filters: Filters | None = None,
        top_n: int = 5,
    ) -> list[Recommendation]:
        liked_titles = liked_titles or set()
        liked_signals = liked_signals or set(tokenize(query))
        filters = filters or Filters()
        candidates = self.vector_store.search(query, top_k=max(top_n * 4, 12))
        filtered = [
            (book, semantic_score)
            for book, semantic_score in candidates
            if normalize_text(book.title) not in liked_titles
            and self._matches_filters(book, filters)
        ]

        ranked = sorted(
            (
                (
                    book,
                    self._final_score(book, semantic_score, liked_signals),
                    semantic_score,
                )
                for book, semantic_score in filtered
            ),
            key=lambda item: item[1],
            reverse=True,
        )

        diversified = self._diversify(ranked, top_n)
        return [
            self._to_recommendation(book, score, semantic_score, liked_signals)
            for book, score, semantic_score in diversified
        ]

    def _build_query(self, request: RecommendationRequest) -> str:
        known_books = find_books_by_title(self.books, request.liked_books)
        known_text = "\n\n".join(book.searchable_text for book in known_books)
        liked_title_text = "Liked books: " + ", ".join(request.liked_books)
        taste_text = f"Taste note: {request.taste_note}" if request.taste_note else ""
        return "\n\n".join(part for part in [liked_title_text, taste_text, known_text] if part)

    def _liked_signals(self, liked_books: list[Book], taste_note: str) -> set[str]:
        signals: set[str] = set()
        for book in liked_books:
            signals.update(normalize_text(value) for value in book.genres)
            signals.update(normalize_text(value) for value in book.themes)
            signals.update(normalize_text(value) for value in book.moods)
        signals.update(tokenize(taste_note))
        return signals

    def _matches_filters(self, book: Book, filters: Filters) -> bool:
        if filters.genre:
            requested_genres = {normalize_text(genre) for genre in filters.genre}
            book_genres = {normalize_text(genre) for genre in book.genres}
            if requested_genres.isdisjoint(book_genres):
                return False

        excluded_authors = {normalize_text(author) for author in filters.exclude_authors}
        if normalize_text(book.author) in excluded_authors:
            return False

        if filters.publication_year_after is not None:
            if book.publication_year is None or book.publication_year <= filters.publication_year_after:
                return False

        if filters.publication_year_before is not None:
            if book.publication_year is None or book.publication_year >= filters.publication_year_before:
                return False

        return True

    def _final_score(
        self,
        book: Book,
        semantic_score: float,
        liked_signals: set[str],
    ) -> float:
        metadata_signals = {
            normalize_text(value) for value in [*book.genres, *book.themes, *book.moods]
        }
        overlap = len(metadata_signals.intersection(liked_signals))
        metadata_score = min(overlap / 4, 1.0)
        rating_score = ((book.average_rating or 3.5) - 3.0) / 2.0
        diversity_bonus = 0.15 if overlap <= 2 else 0.05
        return (
            0.60 * max(semantic_score, 0.0)
            + 0.20 * metadata_score
            + 0.10 * max(min(rating_score, 1.0), 0.0)
            + 0.10 * diversity_bonus
        )

    def _diversify(
        self,
        ranked: list[tuple[Book, float, float]],
        top_n: int,
    ) -> list[tuple[Book, float, float]]:
        selected: list[tuple[Book, float, float]] = []
        seen_authors: set[str] = set()
        dominant_genres: dict[str, int] = {}

        for book, score, semantic_score in ranked:
            author_key = normalize_text(book.author)
            genre_keys = [normalize_text(genre) for genre in book.genres[:2]]
            if author_key in seen_authors:
                continue
            if any(dominant_genres.get(genre, 0) >= 2 for genre in genre_keys):
                continue

            selected.append((book, score, semantic_score))
            seen_authors.add(author_key)
            for genre in genre_keys:
                dominant_genres[genre] = dominant_genres.get(genre, 0) + 1
            if len(selected) == top_n:
                return selected

        for item in ranked:
            if item not in selected:
                selected.append(item)
            if len(selected) == top_n:
                break
        return selected

    def _to_recommendation(
        self,
        book: Book,
        score: float,
        semantic_score: float,
        liked_signals: set[str],
    ) -> Recommendation:
        metadata_values = [*book.themes, *book.moods, *book.genres]
        matched = [
            value
            for value in metadata_values
            if normalize_text(value) in liked_signals
        ][:4]
        if not matched:
            matched = metadata_values[:3]

        difference = self._difference_signal(book, liked_signals)
        explanation = (
            f"This may fit because it shares {', '.join(matched[:3]).lower()} "
            f"with your stated taste while adding {difference.lower()}."
        )

        return Recommendation(
            title=book.title,
            author=book.author,
            score=round(score, 3),
            matched_signals=matched,
            explanation=explanation,
            genres=book.genres,
            themes=book.themes,
            moods=book.moods,
            publication_year=book.publication_year,
            source_url=book.source_url,
        )

    def _difference_signal(self, book: Book, liked_signals: set[str]) -> str:
        for value in [*book.themes, *book.moods, *book.genres]:
            if normalize_text(value) not in liked_signals:
                return value
        return "a distinct voice and setting"
