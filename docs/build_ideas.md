# Build Ideas

This file captures periodic core ideas, design decisions, and deferred thoughts for ShelfSense.

## 2026-05-29: Project Memory Workflow

- Keep project memory inside the repository so it travels with the code.
- Maintain a latest-session file for resuming work quickly.
- Maintain a build log for chronological implementation history.
- Maintain this ideas file for architecture decisions, tradeoffs, and future portfolio write-up material.

## Initial Recommended MVP Shape

- Backend: FastAPI.
- Frontend: Streamlit for a fast local demo.
- Embeddings: deterministic local hashing for the first runnable version; local `sentence-transformers` can replace this once model downloads are acceptable.
- Vector store: JSON-persisted local vectors for the first runnable version; ChromaDB can replace this behind the same retrieval boundary.
- Dataset: bundled curated JSON dataset to avoid API/network dependency for the first version.
- Ranking: weighted score combining semantic similarity, genre/theme overlap, rating signal, and diversity.
- Explanations: deterministic metadata-grounded explanations first; LLM-generated explanations can be added later.

## Product Principle

ShelfSense should recommend based on semantic taste signals rather than only genre or popularity. Explanations should say why a recommendation fits and should be grounded in book metadata.

## Deferred Ideas

- Add Open Library or Google Books ingestion after the local dataset works.
- Upgrade embeddings to `sentence-transformers` and persistence to ChromaDB after the baseline app is verified.
- Decide whether selected remote books should be saved into the local catalogue or used only as temporary recommendation context.
- Add Docker and deployment docs after the local app is functional.
- Add evaluation cases for retrieval relevance, diversity, and explanation support.
- Add optional LLM-as-judge evaluation later.

## 2026-05-29: First MVP Scaffold Notes

- The first implementation prioritizes a runnable local app over model quality.
- The hashing embedder is deterministic and test-friendly, but it is not a substitute for real semantic embeddings.
- The recommendation service already has a clean boundary for replacing the embedder/vector store.
- Deterministic explanations reduce hallucination risk because they only use catalogue metadata.

## 2026-05-30: Remote Lookup Flow

- Open Library is a good first remote source because it supports title search without an API key.
- The UI should show multiple possible matches for ambiguous titles rather than assuming the first result is correct.
- The selected remote book's title, author, subjects, and description are combined with the user's review to form the recommendation query.
- The current recommendation targets remain the curated local catalogue, keeping output quality bounded while remote input improves user context.
- Future improvement: cache remote responses on disk and optionally promote selected remote works into `data/books.json` after metadata review.
