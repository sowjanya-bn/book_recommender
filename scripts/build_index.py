from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shelfsense.dataset import load_books
from shelfsense.vector_store import LocalVectorStore


def main() -> None:
    store = LocalVectorStore(load_books())
    store.rebuild()
    print("Built local ShelfSense vector index.")


if __name__ == "__main__":
    main()
