import re
import yaml
from pathlib import Path
from typing import Any

def parse_frontmatter_markdown(content: str) -> tuple[dict[str, Any], str]:
    """Extract YAML front-matter and markdown body."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
    if match:
        raw_yaml, body = match.group(1), match.group(2)
        try:
            metadata = yaml.safe_load(raw_yaml) or {}
        except Exception:
            metadata = {}
        return metadata, body
    return {}, content

def chunk_markdown_text(
    text: str,
    base_metadata: dict[str, Any],
    max_chunk_chars: int = 1200,
    overlap_chars: int = 150
) -> list[dict[str, Any]]:
    """
    Split markdown text into structured semantic chunks by headers and paragraphs.
    Every chunk explicitly retains and embeds the section title at the top of its text.
    Targeting ~300 to 500 tokens (approx 1200-1500 characters) with overlap.
    """
    # Split by markdown headers first
    sections = re.split(r"\n(?=#{1,4}\s+)", text)
    chunks = []
    chunk_index = 0

    for section in sections:
        section = section.strip()
        if not section:
            continue

        # Extract header title if present
        header_match = re.match(r"^(#{1,4})\s+(.+?)\n", section)
        raw_title = header_match.group(2).strip() if header_match else base_metadata.get("topic", "General")
        section_title = re.sub(r"^#+\s*", "", raw_title).strip()

        # Build chunk text ensuring title is explicitly part of the embedded text
        def format_chunk_text(body_text: str) -> str:
            clean_body = body_text.strip()
            if clean_body.startswith("Title:"):
                return clean_body
            return f"Title: {section_title}\n\n{clean_body}"

        # If section is small enough, keep as single chunk
        if len(section) <= max_chunk_chars:
            chunk_id = f"{base_metadata.get('product', 'doc')}_{base_metadata.get('topic', 'sec')}_{chunk_index}"
            meta = dict(base_metadata)
            meta["section_title"] = section_title
            meta["chunk_id"] = chunk_id
            chunks.append({
                "id": chunk_id,
                "text": format_chunk_text(section),
                "metadata": meta
            })
            chunk_index += 1
        else:
            # Paragraph level chunking with sliding overlap
            paragraphs = section.split("\n\n")
            current_chunk = []
            current_len = 0

            for para in paragraphs:
                para = para.strip()
                if not para:
                    continue

                if current_len + len(para) > max_chunk_chars and current_chunk:
                    chunk_id = f"{base_metadata.get('product', 'doc')}_{base_metadata.get('topic', 'sec')}_{chunk_index}"
                    meta = dict(base_metadata)
                    meta["section_title"] = section_title
                    meta["chunk_id"] = chunk_id
                    chunks.append({
                        "id": chunk_id,
                        "text": format_chunk_text("\n\n".join(current_chunk)),
                        "metadata": meta
                    })
                    chunk_index += 1

                    # Keep last paragraph for overlap if reasonable
                    if len(current_chunk[-1]) <= overlap_chars:
                        current_chunk = [current_chunk[-1], para]
                        current_len = len(current_chunk[0]) + len(para)
                    else:
                        current_chunk = [para]
                        current_len = len(para)
                else:
                    current_chunk.append(para)
                    current_len += len(para)

            if current_chunk:
                chunk_id = f"{base_metadata.get('product', 'doc')}_{base_metadata.get('topic', 'sec')}_{chunk_index}"
                meta = dict(base_metadata)
                meta["section_title"] = section_title
                meta["chunk_id"] = chunk_id
                chunks.append({
                    "id": chunk_id,
                    "text": format_chunk_text("\n\n".join(current_chunk)),
                    "metadata": meta
                })
                chunk_index += 1

    return chunks
