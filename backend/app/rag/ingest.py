import os
import sys
from pathlib import Path

# Add project root to sys.path so app or backend can be imported
CURRENT_FILE = Path(__file__).resolve()
BACKEND_DIR = CURRENT_FILE.parent.parent.parent
REPO_ROOT = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import pypdf
from backend.app.core.config import settings
from backend.app.rag.chunker import parse_frontmatter_markdown, chunk_markdown_text
from backend.app.rag.store import get_chroma_client, get_or_create_collection, COLLECTION_NAME

def extract_pdf_fallback(pdf_path: Path) -> list[str]:
    """Extract page text using pypdf with pdfplumber fallback."""
    pages = []
    try:
        reader = pypdf.PdfReader(str(pdf_path))
        for p in reader.pages:
            t = p.extract_text() or ""
            pages.append(t)
    except Exception as e:
        print(f"pypdf extraction warning on {pdf_path.name}: {e}. Trying pdfplumber...")
        try:
            import pdfplumber
            with pdfplumber.open(str(pdf_path)) as pdf:
                for p in pdf.pages:
                    pages.append(p.extract_text() or "")
        except Exception as e2:
            print(f"pdfplumber extraction failed: {e2}")
    return pages

def ingest_knowledge_base():
    """
    Idempotent knowledge ingestion script.
    Scans curated Markdown documents in knowledge/smart_cookie and knowledge/cjn,
    chunks them with metadata, and upserts them into Chroma DB.
    """
    print(f"--- Starting Knowledge Ingestion into Chroma DB ---")
    print(f"Storage path: {settings.CHROMA_PERSIST_DIRECTORY}")
    print(f"Embedding model: {settings.EMBEDDING_MODEL}")

    client = get_chroma_client()
    collection = get_or_create_collection(client)

    knowledge_dirs = [
        REPO_ROOT / "knowledge" / "smart_cookie",
        REPO_ROOT / "knowledge" / "cjn",
        REPO_ROOT / "knowledge" / "career_tips"
    ]

    all_chunks = []
    
    for k_dir in knowledge_dirs:
        if not k_dir.exists():
            print(f"Directory not found: {k_dir}")
            continue

        for md_file in sorted(k_dir.glob("*.md")):
            content = md_file.read_text(encoding="utf-8")
            metadata, body = parse_frontmatter_markdown(content)
            
            # Ensure mandatory fields
            metadata.setdefault("source_file", md_file.name)
            metadata.setdefault("sensitivity", "public")
            
            chunks = chunk_markdown_text(body, metadata)
            print(f"Processed {md_file.relative_to(REPO_ROOT)}: {len(chunks)} chunks")
            all_chunks.extend(chunks)

    if not all_chunks:
        print("ERROR: No chunks generated. Check knowledge files.")
        return

    # Delete existing items in collection to guarantee clean idempotency
    existing_count = collection.count()
    if existing_count > 0:
        print(f"Clearing {existing_count} existing documents in {COLLECTION_NAME}...")
        client.delete_collection(COLLECTION_NAME)
        collection = get_or_create_collection(client)

    ids = [c["id"] for c in all_chunks]
    documents = [c["text"] for c in all_chunks]
    metadatas = [c["metadata"] for c in all_chunks]

    # Chroma upsert
    batch_size = 50
    for i in range(0, len(all_chunks), batch_size):
        end = min(i + batch_size, len(all_chunks))
        collection.add(
            ids=ids[i:end],
            documents=documents[i:end],
            metadatas=metadatas[i:end]
        )

    final_count = collection.count()
    print(f"SUCCESS: Ingestion complete! Total chunks stored in Chroma: {final_count}")

if __name__ == "__main__":
    ingest_knowledge_base()
