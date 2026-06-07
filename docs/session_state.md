# Session State

This file is the resume point for active work on ShelfSense.

## Project

- Name: ShelfSense
- Goal: Build a small production-style personalised book recommendation app using ingestion, embeddings, semantic search, metadata-aware ranking, an API, and a simple frontend.
- Spec: `book_recommender_spec.md`

## Current Session

- Status: Version 0.1/0.2/early 0.3 MVP scaffold is implemented, with remote Open Library lookup added.
- Last user request: Add remote API lookup for a chosen book, pull possible matches and descriptions, combine with the user's review, and recommend from both.
- Current implementation phase: Local MVP scaffold.

## Working Decisions

- Use repo docs as the source of truth for project memory.
- Use `docs/session_state.md` for the latest resumable session state.
- Use `docs/build_ideas.md` for periodic core build ideas and design decisions.
- Use `docs/build_log.md` for chronological implementation notes.
- Periodic update policy: while active work is happening, update memory files every couple of hours or at meaningful milestones. If activity stops, stop updates. Resume updates after a new user request.
- First implementation uses deterministic local hashing embeddings and JSON vector persistence so the MVP is runnable without model downloads.
- FastAPI and Streamlit are installed in a workspace-local `.venv`.
- Remote book lookup uses Open Library's public Search API and work JSON records.
- Remote book data is used as recommendation query context; it is not yet stored in the local catalogue.

## Implemented

- Curated dataset: `data/books.json`
- Recommendation package: `shelfsense/`
- FastAPI app: `shelfsense/api.py`
- Streamlit app: `app/streamlit_app.py`
- Local index build script: `scripts/build_index.py`
- Remote API client: `shelfsense/open_library.py`
- Tests: `tests/test_recommender.py`
- Dependencies: `requirements.txt`

## Verification

- `.venv/bin/python -m pytest`: 2 passed.
- `.venv/bin/python scripts/build_index.py`: passed.
- FastAPI `TestClient` check for `/health` and `/recommend`: passed.
- Streamlit server started on `http://localhost:8501`.
- HTTP check to `http://127.0.0.1:8501`: 200 OK.
- In-app browser verification was attempted, but the browser surface was unavailable in this session.
- Fixed Streamlit import path so `app/streamlit_app.py` can import the top-level `shelfsense` package when launched by Streamlit.
- Live Open Library lookup for `Piranesi`: passed.
- FastAPI remote lookup and remote recommendation check: passed.
- `.venv/bin/python -m pytest`: 5 passed after adding remote parser tests.

## Last Completed Step

- Read `book_recommender_spec.md`.
- Discussed project memory and resume workflow.
- Created initial docs structure.
- Built the first local MVP scaffold.
- Installed dependencies into `.venv`.
- Started Streamlit on port 8501.
- Fixed `ModuleNotFoundError: No module named 'shelfsense'` in the Streamlit app.
- Added remote lookup and remote recommendation flow.

## Next Step

Improve the MVP quality: persist selected remote books optionally, add stronger search/recommendation evaluation cases, polish the Streamlit UI, and decide whether to upgrade embeddings/vector storage to `sentence-transformers` plus ChromaDB.
