"""Load corpus markdown files into Chroma.

Run with: python -m rag.ingest
Re-run whenever you add or edit corpus files.
"""

import hashlib
import re
from pathlib import Path

import chromadb


CORPUS_DIR = Path(__file__).parent / "corpus"
CHUNK_SIZE = 500   # characters per chunk
DB_PATH = "./chroma_db"


def chunk_text(text: str) -> list[str]:
    """Split text on paragraph breaks, then pack into ~CHUNK_SIZE windows."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, buf = [], ""
    for p in paragraphs:
        if len(buf) + len(p) + 2 <= CHUNK_SIZE:
            buf = f"{buf}\n\n{p}".strip()
        else:
            if buf:
                chunks.append(buf)
            buf = p
    if buf:
        chunks.append(buf)
    return chunks


def main():
    client = chromadb.PersistentClient(path=DB_PATH)

    # Wipe existing collection so re-runs are idempotent
    try:
        client.delete_collection("survey_knowledge")
    except Exception:
        pass

    collection = client.create_collection(name="survey_knowledge")

    files = sorted(CORPUS_DIR.glob("*.md"))
    if not files:
        print(f"No .md files found in {CORPUS_DIR}")
        return

    ids, docs, metas = [], [], []
    for f in files:
        text = f.read_text(encoding="utf-8")
        for i, chunk in enumerate(chunk_text(text)):
            chunk_id = hashlib.md5(f"{f.name}:{i}".encode()).hexdigest()[:12]
            ids.append(chunk_id)
            docs.append(chunk)
            metas.append({"source": f.name, "chunk_index": i})

    collection.add(ids=ids, documents=docs, metadatas=metas)
    print(f"✅ Ingested {len(docs)} chunks from {len(files)} files into {DB_PATH}")


if __name__ == "__main__":
    main()