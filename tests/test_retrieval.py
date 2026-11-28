import pytest
from backend.app.rag.retriever import detect_product, RAGRetriever

def test_detect_product():
    assert detect_product("How do I earn green points in Smart Cookie?") == "Smart Cookie"
    assert detect_product("Tell me about CJN video job shows") == "CJN"
    assert detect_product("What is Career Tank on CJN?") == "CJN"
    assert detect_product("How can students redeem coupons in Smart Cookie?") == "Smart Cookie"
    assert detect_product("Hello there, how are you?") == "both"

def test_retriever_filter_and_results():
    retriever = RAGRetriever()
    # Query for Smart Cookie points
    sc_results = retriever.retrieve("Green Points for teachers", top_k=2)
    assert len(sc_results) > 0
    assert sc_results[0]["metadata"]["product"] == "Smart Cookie"

    # Query for CJN shows
    cjn_results = retriever.retrieve("Career Tank placement show", top_k=2)
    assert len(cjn_results) > 0
    assert cjn_results[0]["metadata"]["product"] == "CJN"
