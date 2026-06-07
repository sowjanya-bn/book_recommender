from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from shelfsense.models import RemoteBookCandidate


OPEN_LIBRARY_BASE_URL = "https://openlibrary.org"


class OpenLibraryError(RuntimeError):
    pass


@dataclass(frozen=True)
class OpenLibraryClient:
    timeout_seconds: float = 10.0

    @lru_cache(maxsize=128)
    def search_books(self, title: str, limit: int = 5) -> list[RemoteBookCandidate]:
        params = urlencode(
            {
                "title": title,
                "limit": limit,
                "fields": "key,title,author_name,first_publish_year,subject",
            }
        )
        payload = self._get_json(f"{OPEN_LIBRARY_BASE_URL}/search.json?{params}")
        candidates = [_candidate_from_search_doc(doc) for doc in payload.get("docs", [])]
        return [candidate for candidate in candidates if candidate.work_key][:limit]

    @lru_cache(maxsize=256)
    def get_work(self, work_key: str) -> RemoteBookCandidate:
        normalized_key = _normalize_work_key(work_key)
        payload = self._get_json(f"{OPEN_LIBRARY_BASE_URL}{normalized_key}.json")
        return _candidate_from_work_payload(payload, normalized_key)

    def enrich_candidates(
        self,
        candidates: list[RemoteBookCandidate],
        limit: int = 5,
    ) -> list[RemoteBookCandidate]:
        enriched: list[RemoteBookCandidate] = []
        for candidate in candidates[:limit]:
            try:
                work = self.get_work(candidate.work_key)
            except OpenLibraryError:
                enriched.append(candidate)
                continue

            enriched.append(
                candidate.model_copy(
                    update={
                        "description": work.description or candidate.description,
                        "subjects": work.subjects or candidate.subjects,
                        "source_url": work.source_url or candidate.source_url,
                    }
                )
            )
        return enriched

    def _get_json(self, url: str) -> dict[str, Any]:
        request = Request(url, headers={"User-Agent": "ShelfSense/0.1"})
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raise OpenLibraryError(f"Open Library returned HTTP {error.code}") from error
        except URLError as error:
            raise OpenLibraryError(f"Could not reach Open Library: {error.reason}") from error
        except TimeoutError as error:
            raise OpenLibraryError("Open Library request timed out") from error
        except json.JSONDecodeError as error:
            raise OpenLibraryError("Open Library returned invalid JSON") from error


def _candidate_from_search_doc(doc: dict[str, Any]) -> RemoteBookCandidate:
    author_names = doc.get("author_name") or []
    subjects = doc.get("subject") or []
    work_key = doc.get("key") or ""
    return RemoteBookCandidate(
        title=doc.get("title") or "Untitled",
        author=", ".join(author_names[:2]) if author_names else "Unknown author",
        work_key=work_key,
        first_publish_year=doc.get("first_publish_year"),
        subjects=[str(subject) for subject in subjects[:20]],
        source_url=f"{OPEN_LIBRARY_BASE_URL}{work_key}" if work_key else None,
    )


def _candidate_from_work_payload(
    payload: dict[str, Any],
    work_key: str,
) -> RemoteBookCandidate:
    authors = payload.get("authors") or []
    subjects = payload.get("subjects") or []
    return RemoteBookCandidate(
        title=payload.get("title") or "Untitled",
        author=_authors_from_work_payload(authors),
        work_key=work_key,
        first_publish_year=_first_publish_year(payload),
        subjects=[str(subject) for subject in subjects[:20]],
        description=_description_from_payload(payload.get("description")),
        source_url=f"{OPEN_LIBRARY_BASE_URL}{work_key}",
    )


def _description_from_payload(description: Any) -> str:
    if isinstance(description, str):
        return description.strip()
    if isinstance(description, dict):
        return str(description.get("value") or "").strip()
    return ""


def _authors_from_work_payload(authors: list[dict[str, Any]]) -> str:
    author_keys = []
    for author in authors[:2]:
        key = author.get("author", {}).get("key")
        if key:
            author_keys.append(key.rsplit("/", maxsplit=1)[-1])
    return ", ".join(author_keys) if author_keys else "Unknown author"


def _first_publish_year(payload: dict[str, Any]) -> int | None:
    value = payload.get("first_publish_date")
    if not value:
        return None
    for token in str(value).replace(",", " ").split():
        if token.isdigit() and len(token) == 4:
            return int(token)
    return None


def _normalize_work_key(work_key: str) -> str:
    if work_key.startswith("/works/"):
        return work_key
    if work_key.startswith("OL"):
        return f"/works/{work_key}"
    return work_key
