"""
ingest.py — Builds the knowledge base.

Pipeline: PDFs -> extract text -> chunk -> embed (free, local model) -> store in ChromaDB.

Run this once whenever you add/change documents in ./data/:
    python ingest.py
"""

import os
import glob
import pdfplumber
import chromadb
from chromadb.utils import embedding_functions

DATA_DIR = "data"
DB_DIR = "chroma_db"
COLLECTION_NAME = "industrial_knowledge"
CHUNK_SIZE = 800       # characters per chunk
CHUNK_OVERLAP = 150    # overlap between chunks so context isn't cut mid-sentence


def extract_text_by_page(pdf_path):
    """Returns a list of (page_number, text) tuples."""
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append((i, text))
    return pages


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Simple sliding-window chunker."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
        if start <= 0:
            break
    return chunks


def build_knowledge_base():
    pdf_files = glob.glob(os.path.join(DATA_DIR, "*.pdf"))
    if not pdf_files:
        print(f"No PDFs found in {DATA_DIR}/. Add some PDFs first, or run generate_sample_docs.py")
        return

    print(f"Found {len(pdf_files)} PDF(s). Extracting and chunking...")

    documents, metadatas, ids = [], [], []
    chunk_counter = 0

    for pdf_path in pdf_files:
        filename = os.path.basename(pdf_path)
        pages = extract_text_by_page(pdf_path)
        for page_num, page_text in pages:
            for chunk in chunk_text(page_text):
                if not chunk.strip():
                    continue
                documents.append(chunk)
                metadatas.append({"source": filename, "page": page_num})
                ids.append(f"chunk_{chunk_counter}")
                chunk_counter += 1

    print(f"Created {chunk_counter} chunks. Loading embedding model (free, runs locally)...")

    # Free, local embedding model — no API key required, downloads once (~80MB) and caches.
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(path=DB_DIR)
    # Reset collection each run so re-ingesting doesn't duplicate chunks
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(name=COLLECTION_NAME, embedding_function=embed_fn)

    print("Embedding and storing chunks in ChromaDB (this runs locally, free)...")
    batch_size = 100
    for i in range(0, len(documents), batch_size):
        collection.add(
            documents=documents[i:i + batch_size],
            metadatas=metadatas[i:i + batch_size],
            ids=ids[i:i + batch_size],
        )

    print(f"Done. Knowledge base built at ./{DB_DIR} with {chunk_counter} chunks "
          f"from {len(pdf_files)} document(s).")


if __name__ == "__main__":
    build_knowledge_base()
