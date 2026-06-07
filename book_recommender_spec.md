# Book Recommender System: Project Specification

## 1. Project Name

**ShelfSense**

A personalised book recommendation system that suggests books based on what a user has already enjoyed, using semantic search, metadata filtering and lightweight ranking.

## 2. Project Goal

The goal is to build a small but production-style recommendation application that demonstrates document ingestion, text processing, embeddings, semantic search, re-ranking, API development and deployment.

The system should allow a user to enter books they have liked, describe what they enjoyed about them and receive thoughtful book recommendations with short explanations.

The focus is not only on “similar books,” but on **why** a book may suit the reader.

## 3. Core Idea

Most book recommendation systems rely heavily on genre, popularity or purchase history. This project will instead focus on semantic taste signals.

For example, if a user liked:

- slow literary fiction about memory
- morally complex characters
- books with quiet emotional tension
- speculative fiction with philosophical themes

The system should recommend books that match these deeper qualities, not just books from the same genre.

## 4. Target Users

The initial target users are casual readers who want better recommendations than generic bestseller lists.

Secondary users include:

- book club members
- students looking for themed reading
- readers trying to explore new genres
- people who know what they liked but struggle to describe what they want next

## 5. Key User Flow

1. User enters one or more books they liked.
2. User optionally adds a short note about what they liked.
3. System retrieves candidate books using semantic similarity.
4. System applies filters such as genre, author, publication period or mood.
5. System re-ranks results using a hybrid scoring method.
6. System returns recommended books with explanations.

Example output:

> Because you liked *Never Let Me Go* for its quiet emotional restraint and ethical unease, you may enjoy *The Memory Police*. It has a similarly understated speculative premise, emotional distance and a haunting atmosphere.

## 6. Minimum Viable Product

The MVP should include:

- A small curated book dataset
- Book ingestion pipeline
- Text cleaning and metadata extraction
- Embedding generation
- Vector search
- Basic keyword or metadata filtering
- Recommendation API
- Simple frontend
- Deployment to a cloud platform
- Basic logging and evaluation

## 7. Dataset

The initial dataset can be built from publicly available book metadata.

Each book record should include:

- title
- author
- description
- genre
- themes
- publication year
- average rating, if available
- source URL, if available
- tags or mood labels
- optional: similar books from external sources

Possible sources:

- Open Library API
- Google Books API
- Project Gutenberg metadata
- Goodreads-style manually curated lists, if used carefully and not scraped against terms
- Kaggle book datasets, if licensing allows

For the first version, a curated dataset of 500 to 2,000 books is enough.

## 8. Ingestion Pipeline

The ingestion pipeline should:

1. Load raw book data from CSV, JSON or API.
2. Normalise fields such as title, author and genre.
3. Clean descriptions.
4. Generate a combined searchable text field.

Example combined text:

```text
Title: The Left Hand of Darkness
Author: Ursula K. Le Guin
Genres: Science Fiction, Literary Fiction
Themes: gender, politics, exile, anthropology, identity
Description: ...
```

5. Generate embeddings for each book.
6. Store metadata and embeddings in a searchable database.

## 9. Search and Retrieval

The system should support semantic retrieval using embeddings.

Possible vector stores:

- FAISS for local development
- ChromaDB for simple local persistence
- PostgreSQL with pgvector for a more deployable version
- OpenSearch or Elasticsearch later, if hybrid search becomes important

Initial recommendation logic:

```text
user_input = liked books + optional taste description
embed user_input
retrieve top_k semantically similar books
remove books already mentioned by user
apply metadata filters
rerank candidates
return top_n recommendations
```

## 10. Ranking Strategy

The first version can use a simple weighted score:

```text
final_score =
  0.60 * semantic_similarity
+ 0.20 * genre/theme_match
+ 0.10 * popularity_or_rating_signal
+ 0.10 * diversity_bonus
```

The ranking should avoid returning books that are too obvious or too repetitive.

For example, if the user liked one fantasy book, the system should not return only ten books from the same fantasy subgenre unless requested.

## 11. Recommendation Explanation

Each recommendation should include a short explanation.

Explanation format:

```text
Recommended book: [Title] by [Author]

Why this fits:
- Similar theme: ...
- Similar mood: ...
- Difference: ...
```

The explanation should be grounded in retrieved metadata, not invented.

In later versions, an LLM can generate more natural explanations using the retrieved book data as context.

## 12. Application Architecture

Recommended architecture:

```text
Frontend
  |
  v
Backend API
  |
  v
Recommendation Service
  |
  +-- Metadata Store
  +-- Vector Store
  +-- Ranking Module
  +-- Explanation Module
```

Suggested stack:

- Python
- FastAPI
- PostgreSQL + pgvector or ChromaDB
- SentenceTransformers for embeddings
- Optional: OpenAI, Gemini or local LLM for explanation generation
- React, Next.js or simple Streamlit frontend
- Docker for packaging
- Render, Railway, Fly.io, AWS or GCP for deployment

## 13. API Design

### POST `/recommend`

Request:

```json
{
  "liked_books": ["Never Let Me Go", "Piranesi"],
  "taste_note": "I like quiet, strange books with emotional depth and mystery.",
  "filters": {
    "genre": ["literary fiction", "speculative fiction"],
    "exclude_authors": [],
    "publication_year_after": 1950
  },
  "top_n": 5
}
```

Response:

```json
{
  "recommendations": [
    {
      "title": "The Memory Police",
      "author": "Yoko Ogawa",
      "score": 0.87,
      "matched_signals": ["quiet atmosphere", "memory", "speculative premise"],
      "explanation": "This may fit because..."
    }
  ]
}
```

### GET `/books/search`

Allows a user to search for books in the local catalogue.

### GET `/health`

Basic health check endpoint for deployment.

## 14. Evaluation

The system should include lightweight evaluation.

### Retrieval Quality

Create test cases:

```text
Input: I liked Piranesi because of its dreamlike setting and mystery.
Expected: books with surreal architecture, mystery, literary fantasy or atmospheric speculative fiction.
```

Measure:

- whether retrieved books are relevant
- whether recommendations are diverse
- whether explanations match book metadata
- whether obvious mismatches are avoided

### Human Evaluation

Ask users to rate:

- relevance
- novelty
- explanation quality
- likelihood of reading the recommendation

### LLM-as-Judge Evaluation

Optional later step:

Use an LLM to judge whether the recommendation explanation is supported by the metadata.

## 15. Deployment Plan

The project should include deployment experience.

### Simple route

- Frontend: Streamlit Community Cloud or Render
- Backend: Render or Railway
- Vector store: ChromaDB persisted locally for demo
- Dataset: bundled small JSON or SQLite file

### More job-relevant route

- Backend: FastAPI on AWS ECS, AWS App Runner or EC2
- Database: PostgreSQL with pgvector
- Object storage: S3 for raw datasets
- Containerisation: Docker
- CI/CD: GitHub Actions

For portfolio value, the AWS version is stronger, even if the first version starts locally.

## 16. Non-Goals for MVP

The MVP will not:

- scrape copyrighted book reviews without permission
- build a full social reading platform
- support user accounts initially
- use complex collaborative filtering
- train a custom recommendation model from scratch
- guarantee perfect recommendations

## 17. Version Roadmap

### Version 0.1: Local Prototype

- Curated dataset
- Embeddings
- Local vector search
- CLI or notebook demo

### Version 0.2: API Version

- FastAPI backend
- Recommendation endpoint
- Basic ranking module
- JSON responses

### Version 0.3: Frontend Demo

- Simple UI
- User enters liked books and taste note
- Recommendations displayed with explanations

### Version 0.4: Deployed Version

- Dockerised backend
- Hosted application
- Basic monitoring/logging
- README with architecture diagram

### Version 0.5: Portfolio Version

- Hybrid search
- Re-ranking
- Evaluation suite
- Deployment notes
- Cost estimate
- Case study write-up

## 18. Portfolio Positioning

This project should be presented as:

> A deployed semantic recommendation system that combines document ingestion, embeddings, vector search, metadata-aware ranking and explanation generation to provide personalised book recommendations.

This demonstrates practical skills in:

- applied AI systems
- RAG-style retrieval
- semantic search
- ranking and re-ranking
- backend API design
- data pipelines
- deployment
- evaluation

## 19. Why This Project Is Worth Building

This project is useful because it is small enough to complete, but rich enough to demonstrate real AI engineering skills.

It avoids being another generic chatbot. Instead, it shows how retrieval, ranking, metadata and explanation can work together in a focused product.

It is also personally meaningful because books are subjective, emotional and taste-driven. A good recommender should not only match categories. It should understand why a reader liked something and help them find the next book that feels right.
