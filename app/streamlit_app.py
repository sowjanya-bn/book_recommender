from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shelfsense.models import Filters, RecommendationRequest
from shelfsense.open_library import OpenLibraryClient, OpenLibraryError
from shelfsense.recommender import RecommendationService


@st.cache_resource
def get_service() -> RecommendationService:
    return RecommendationService()


@st.cache_resource
def get_open_library_client() -> OpenLibraryClient:
    return OpenLibraryClient()


st.set_page_config(page_title="ShelfSense", layout="wide")

st.title("ShelfSense")
st.caption("Personalised book recommendations based on taste signals, not just genre.")

GENRE_OPTIONS = [
    "literary fiction",
    "speculative fiction",
    "science fiction",
    "fantasy",
    "mystery",
    "historical fiction",
    "classics",
]


def render_recommendations(recommendations):
    if not recommendations:
        st.warning("No recommendations matched the current filters.")
        return

    for recommendation in recommendations:
        with st.container(border=True):
            st.subheader(f"{recommendation.title} by {recommendation.author}")
            st.write(recommendation.explanation)
            st.caption(
                "Matched signals: "
                + ", ".join(recommendation.matched_signals)
                + f" | Score: {recommendation.score}"
            )
            st.write(
                {
                    "genres": recommendation.genres,
                    "themes": recommendation.themes,
                    "moods": recommendation.moods,
                    "publication_year": recommendation.publication_year,
                }
            )


local_tab, remote_tab = st.tabs(["Local catalogue", "Remote lookup"])

with local_tab:
    with st.form("recommendation_form"):
        liked_books_text = st.text_area(
            "Books you liked",
            placeholder="Never Let Me Go\nPiranesi",
            height=100,
        )
        taste_note = st.text_area(
            "What did you like about them?",
            placeholder="Quiet, strange books with emotional depth and mystery.",
            height=120,
        )

        left, middle, right = st.columns(3)
        with left:
            genres = st.multiselect("Genre filter", GENRE_OPTIONS, key="local_genres")
        with middle:
            publication_year_after = st.number_input(
                "Published after",
                min_value=0,
                max_value=2030,
                value=1950,
                step=1,
                key="local_year_after",
            )
        with right:
            top_n = st.slider("Recommendations", min_value=1, max_value=10, value=5)

        submitted = st.form_submit_button("Recommend")

    if submitted:
        liked_books = [line.strip() for line in liked_books_text.splitlines() if line.strip()]
        request = RecommendationRequest(
            liked_books=liked_books,
            taste_note=taste_note,
            filters=Filters(
                genre=genres,
                publication_year_after=publication_year_after or None,
            ),
            top_n=top_n,
        )
        render_recommendations(get_service().recommend(request))

with remote_tab:
    search_title = st.text_input(
        "Book title",
        placeholder="The Bell Jar",
        key="remote_search_title",
    )

    if st.button("Find matching books"):
        if not search_title.strip():
            st.warning("Enter a book title to search.")
        else:
            try:
                raw_candidates = get_open_library_client().search_books(search_title, limit=5)
                st.session_state["remote_candidates"] = get_open_library_client().enrich_candidates(
                    raw_candidates,
                    limit=5,
                )
            except OpenLibraryError as error:
                st.session_state["remote_candidates"] = []
                st.error(str(error))

    candidates = st.session_state.get("remote_candidates", [])
    if candidates:
        labels = [
            f"{candidate.title} by {candidate.author}"
            + (
                f" ({candidate.first_publish_year})"
                if candidate.first_publish_year
                else ""
            )
            for candidate in candidates
        ]
        selected_label = st.radio("Choose the closest match", labels)
        selected = candidates[labels.index(selected_label)]

        if selected.description:
            st.write(selected.description)
        else:
            st.info("Open Library did not provide a description for this work.")

        with st.form("remote_recommendation_form"):
            user_review = st.text_area(
                "Your review or notes",
                placeholder="What did you like about this book? Mention mood, themes, character dynamics, pacing, or anything you want more of.",
                height=140,
            )
            left, middle, right = st.columns(3)
            with left:
                remote_genres = st.multiselect(
                    "Genre filter",
                    GENRE_OPTIONS,
                    key="remote_genres",
                )
            with middle:
                remote_year_after = st.number_input(
                    "Published after",
                    min_value=0,
                    max_value=2030,
                    value=1950,
                    step=1,
                    key="remote_year_after",
                )
            with right:
                remote_top_n = st.slider(
                    "Recommendations",
                    min_value=1,
                    max_value=10,
                    value=5,
                    key="remote_top_n",
                )

            remote_submitted = st.form_submit_button("Recommend from this book")

        if remote_submitted:
            query = "\n\n".join(
                part
                for part in [
                    selected.searchable_text,
                    f"Reader review: {user_review}" if user_review else "",
                ]
                if part
            )
            signals = {
                value.casefold()
                for value in [*selected.subjects[:12], *user_review.split()]
                if len(value) > 2
            }
            recommendations = get_service().recommend_from_context(
                query=query,
                liked_titles={selected.title.casefold()},
                liked_signals=signals,
                filters=Filters(
                    genre=remote_genres,
                    publication_year_after=remote_year_after or None,
                ),
                top_n=remote_top_n,
            )
            render_recommendations(recommendations)
