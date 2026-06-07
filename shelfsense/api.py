from __future__ import annotations

from fastapi import FastAPI, Query

from shelfsense.dataset import load_books, search_books
from shelfsense.models import (
    BookSearchResponse,
    RecommendationRequest,
    RecommendationResponse,
    RemoteRecommendationRequest,
    RemoteSearchResponse,
)
from shelfsense.open_library import OpenLibraryClient
from shelfsense.recommender import RecommendationService


app = FastAPI(title="ShelfSense", version="0.1.0")
books = load_books()
service = RecommendationService(books)
open_library = OpenLibraryClient()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/books/search", response_model=BookSearchResponse)
def books_search(q: str = Query(default="", description="Title, author, genre, or theme")):
    return BookSearchResponse(books=search_books(books, q))


@app.get("/books/remote-search", response_model=RemoteSearchResponse)
def remote_books_search(
    q: str = Query(description="Book title to search in Open Library"),
    limit: int = Query(default=5, ge=1, le=10),
) -> RemoteSearchResponse:
    candidates = open_library.search_books(q, limit=limit)
    return RemoteSearchResponse(candidates=open_library.enrich_candidates(candidates, limit=limit))


@app.post("/recommend", response_model=RecommendationResponse)
def recommend(request: RecommendationRequest) -> RecommendationResponse:
    return RecommendationResponse(recommendations=service.recommend(request))


@app.post("/recommend/remote", response_model=RecommendationResponse)
def recommend_remote(request: RemoteRecommendationRequest) -> RecommendationResponse:
    candidates = open_library.search_books(request.book_title, limit=5)
    selected = None

    if request.selected_work_key:
        selected = open_library.get_work(request.selected_work_key)
    elif candidates:
        selected = open_library.get_work(candidates[0].work_key)

    if selected is None:
        return RecommendationResponse(recommendations=[])

    query = "\n\n".join(
        part
        for part in [
            selected.searchable_text,
            f"Reader review: {request.user_review}" if request.user_review else "",
        ]
        if part
    )
    liked_signals = {
        signal.casefold()
        for signal in [*selected.subjects[:12], *request.user_review.split()]
        if len(signal) > 2
    }
    recommendations = service.recommend_from_context(
        query=query,
        liked_titles={selected.title.casefold()},
        liked_signals=liked_signals,
        filters=request.filters,
        top_n=request.top_n,
    )
    return RecommendationResponse(recommendations=recommendations)
