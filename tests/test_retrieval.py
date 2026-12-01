from backend.app.rag.retriever import HybridCJNRetriever, detect_audience, detect_product


def test_detect_audience_and_product():
    assert detect_product("Tell me about CJN video job shows") == "CJN"
    assert detect_audience("I am a third-year BTech student searching for an internship") == "candidate"
    assert detect_audience("How will CJN help our college placements?") == "college"
    assert detect_audience("How can an employer reach students on CJN?") == "employer"


def test_retriever_hybrid_results():
    retriever = HybridCJNRetriever()
    cjn_results = retriever.retrieve("Shark Tank for Placement", top_k=3, audience="candidate")
    assert len(cjn_results) > 0
    assert any("shark tank" in r["text"].lower() for r in cjn_results)
