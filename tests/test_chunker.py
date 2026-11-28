import pytest
from backend.app.rag.chunker import parse_frontmatter_markdown, chunk_markdown_text

def test_parse_frontmatter():
    sample = """---
product: Smart Cookie
audience: student
topic: points
status: VERIFIED
---
# Points Guide
This is the body content.
"""
    meta, body = parse_frontmatter_markdown(sample)
    assert meta["product"] == "Smart Cookie"
    assert meta["audience"] == "student"
    assert meta["topic"] == "points"
    assert "This is the body content." in body

def test_chunk_markdown_text():
    sample = """# Section 1
First paragraph explaining Smart Cookie rewards for student achievements.

Second paragraph with more details about Green Points.

## Section 2
Detailed paragraph explaining CJN Live Video Job Shows and Resume Lab.
"""
    base_meta = {"product": "TestProd", "topic": "Testing"}
    chunks = chunk_markdown_text(sample, base_meta, max_chunk_chars=150)

    assert len(chunks) >= 2
    for c in chunks:
        assert "id" in c
        assert "text" in c
        assert "metadata" in c
        assert c["metadata"]["product"] == "TestProd"
