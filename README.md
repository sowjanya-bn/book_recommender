# ShelfSense

ShelfSense is a small personalised book recommendation system. It recommends books from a curated local catalogue using semantic taste signals, metadata-aware ranking, and grounded explanations.

The project is based on `book_recommender_spec.md`.

## Current MVP

- Curated local dataset in `data/books.json`
- Deterministic local embeddings for zero-download development
- Local persisted vector index at `data/index.json`
- Metadata-aware ranking and simple diversity controls
- FastAPI backend with `/recommend`, `/books/search`, and `/health`
- Open Library remote title lookup with candidate selection
- Streamlit frontend for local demo
- Basic pytest coverage

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Build the Local Index

```bash
python scripts/build_index.py
```

The app will also build the index automatically on first use.

## Run the API

```bash
uvicorn shelfsense.api:app --reload
```

Example request:

```bash
curl -X POST http://127.0.0.1:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "liked_books": ["Never Let Me Go", "Piranesi"],
    "taste_note": "I like quiet, strange books with emotional depth and mystery.",
    "filters": {
      "genre": ["literary fiction", "speculative fiction"],
      "exclude_authors": [],
      "publication_year_after": 1950
    },
    "top_n": 5
  }'
```

Remote lookup endpoints:

```bash
curl "http://127.0.0.1:8000/books/remote-search?q=Piranesi&limit=3"
```

```bash
curl -X POST http://127.0.0.1:8000/recommend/remote \
  -H "Content-Type: application/json" \
  -d '{
    "book_title": "Piranesi",
    "user_review": "I liked the dreamlike architecture, quiet mystery, and emotional loneliness.",
    "top_n": 5
  }'
```

## Run the Frontend

```bash
streamlit run app/streamlit_app.py
```

Use the `Remote lookup` tab to search Open Library, choose the matching book, add your own review, and recommend from the combined remote metadata plus your notes.

## Test

```bash
pytest
```

## Project Memory

This repo keeps build continuity in:

- `docs/session_state.md`
- `docs/build_ideas.md`
- `docs/build_log.md`

## Data Sources

- Local recommendation catalogue: `data/books.json`
- Remote lookup: Open Library Search API and work JSON records
- Remote records are used as query context; they are not yet persisted into the local catalogue.
