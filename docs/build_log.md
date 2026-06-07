# Build Log

Chronological implementation notes for ShelfSense.

## 2026-05-29

- Read the project specification in `book_recommender_spec.md`.
- Established a memory and resume workflow:
  - `docs/session_state.md` stores the current resumable project state.
  - `docs/build_ideas.md` stores core build ideas and decisions.
  - `docs/build_log.md` stores chronological build notes.
- Built the first local MVP scaffold:
  - `shelfsense/models.py` defines book, filter, request, and response schemas.
  - `shelfsense/dataset.py` loads and searches the local catalogue.
  - `shelfsense/embeddings.py` provides deterministic local hashing embeddings.
  - `shelfsense/vector_store.py` persists local vectors to `data/index.json`.
  - `shelfsense/recommender.py` handles retrieval, filtering, ranking, diversity, and explanations.
  - `shelfsense/api.py` exposes FastAPI routes.
  - `app/streamlit_app.py` provides a simple demo UI.
  - `scripts/build_index.py` rebuilds the local index.
  - `tests/test_recommender.py` covers exclusion and genre filtering behavior.
- Added a curated starter catalogue in `data/books.json`.
- Added dependency and setup docs in `requirements.txt` and `README.md`.
- Created `.venv` and installed dependencies.
- Verification:
  - `.venv/bin/python -m pytest` passed with 2 tests.
  - `.venv/bin/python scripts/build_index.py` passed.
  - FastAPI `TestClient` health and recommendation checks passed.
  - Streamlit started on port 8501 and returned HTTP 200 from `http://127.0.0.1:8501`.
- Fixed a Streamlit launch issue where `app/streamlit_app.py` could not import `shelfsense` because Streamlit executed the script with `app/` as the import root.
- Added Open Library integration:
  - `shelfsense/open_library.py` searches `/search.json` by title and fetches work JSON records for descriptions.
  - `shelfsense/models.py` includes remote candidate and remote recommendation request schemas.
  - `shelfsense/api.py` exposes `/books/remote-search` and `/recommend/remote`.
  - `app/streamlit_app.py` includes a `Remote lookup` tab for candidate selection and user review input.
  - `RecommendationService.recommend_from_context` supports recommendation from arbitrary external book context.
- Added parser tests for Open Library response handling.
- Verification:
  - `.venv/bin/python -m pytest` passed with 5 tests.
  - Live Open Library lookup for `Piranesi` returned multiple candidates with descriptions.
  - FastAPI remote search and remote recommendation checks passed.
