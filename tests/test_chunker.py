from backend.app.rag.chunker import parse_frontmatter_markdown, chunk_markdown_text


def test_parse_frontmatter():
    sample = """---
product: CJN
audience: candidate
topic: shows
status: VERIFIED
---
# Shows Guide
This is the body content.
"""
    meta, body = parse_frontmatter_markdown(sample)
    assert meta["product"] == "CJN"
    assert meta["audience"] == "candidate"
    assert meta["topic"] == "shows"
    assert "This is the body content." in body


def test_chunk_markdown_text():
    sample = """# Section 1
First paragraph explaining CJN video shows for candidates.

Second paragraph with more details about Talent Parade.

## Section 2
Detailed paragraph explaining CJN College Infomercial and TPO Showcase.
"""
    base_meta = {"product": "CJN", "topic": "Shows"}
    chunks = chunk_markdown_text(sample, base_meta, max_chunk_chars=150)

    assert len(chunks) >= 2
    for c in chunks:
        assert "id" in c
        assert "text" in c
        assert "metadata" in c
        assert c["metadata"]["product"] == "CJN"
