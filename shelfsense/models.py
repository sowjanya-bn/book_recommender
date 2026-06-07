from __future__ import annotations

from pydantic import BaseModel, Field


class Book(BaseModel):
    id: str
    title: str
    author: str
    description: str
    genres: list[str] = Field(default_factory=list)
    themes: list[str] = Field(default_factory=list)
    moods: list[str] = Field(default_factory=list)
    publication_year: int | None = None
    average_rating: float | None = None
    source_url: str | None = None

    @property
    def searchable_text(self) -> str:
        parts = [
            f"Title: {self.title}",
            f"Author: {self.author}",
            f"Genres: {', '.join(self.genres)}",
            f"Themes: {', '.join(self.themes)}",
            f"Moods: {', '.join(self.moods)}",
            f"Description: {self.description}",
        ]
        return "\n".join(part for part in parts if part.strip())


class Filters(BaseModel):
    genre: list[str] = Field(default_factory=list)
    exclude_authors: list[str] = Field(default_factory=list)
    publication_year_after: int | None = None
    publication_year_before: int | None = None


class RecommendationRequest(BaseModel):
    liked_books: list[str] = Field(default_factory=list)
    taste_note: str = ""
    filters: Filters = Field(default_factory=Filters)
    top_n: int = Field(default=5, ge=1, le=20)


class RemoteBookCandidate(BaseModel):
    title: str
    author: str = "Unknown author"
    work_key: str
    first_publish_year: int | None = None
    subjects: list[str] = Field(default_factory=list)
    description: str = ""
    source_url: str | None = None

    @property
    def searchable_text(self) -> str:
        return "\n".join(
            [
                f"Title: {self.title}",
                f"Author: {self.author}",
                f"Subjects: {', '.join(self.subjects[:12])}",
                f"Description: {self.description}",
            ]
        )


class RemoteSearchResponse(BaseModel):
    candidates: list[RemoteBookCandidate]


class RemoteRecommendationRequest(BaseModel):
    book_title: str
    selected_work_key: str | None = None
    user_review: str = ""
    filters: Filters = Field(default_factory=Filters)
    top_n: int = Field(default=5, ge=1, le=20)


class Recommendation(BaseModel):
    title: str
    author: str
    score: float
    matched_signals: list[str]
    explanation: str
    genres: list[str]
    themes: list[str]
    moods: list[str]
    publication_year: int | None = None
    source_url: str | None = None


class RecommendationResponse(BaseModel):
    recommendations: list[Recommendation]


class BookSearchResponse(BaseModel):
    books: list[Book]
