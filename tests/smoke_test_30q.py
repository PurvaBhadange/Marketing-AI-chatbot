"""30-question live HTTP + SSE streaming smoke test against http://127.0.0.1:8000."""

from __future__ import annotations

import json
import statistics
import time
import httpx

BASE_URL = "http://127.0.0.1:8000"

QUESTIONS = [
    "What is CJN?",
    "Is CJN a job portal?",
    "Does CJN offer courses?",
    "Is CJN a quiz platform?",
    "Is CJN only for IT or tech people?",
    "Where did the idea for CJN come from?",
    "What is JNN?",
    "Why not use a video-meeting tool for group discussions?",
    "Will CJN guarantee me a job?",
    "Does CJN guarantee a salary?",
    "I am a third-year BTech student searching for an internship. How can CJN help me?",
    "What is Talent Parade?",
    "What is Shark Tank for Placement?",
    "What is the Offer Room on CJN?",
    "What is Project Showcase on CJN?",
    "What is the AI Interview on CJN?",
    "Is the AI Interview on CJN free?",
    "How will CJN help our college placements?",
    "What is a College Infomercial on CJN?",
    "What is the TPO Showcase on CJN?",
    "How does our college stand out among many colleges?",
    "Can our college create its own show on CJN?",
    "How can an employer reach students on CJN?",
    "What is a Company Infomercial on CJN?",
    "What does an employer learn from a CJN group discussion?",
    "Can employers watch student video resumes on CJN?",
    "Is CJN only for freshers?",
    "What is Salary Ladder on CJN?",
    "How can I contact the CJN team?",
    "What are Green Points in Smart Cookie?",
]


def main() -> None:
    health = httpx.get(f"{BASE_URL}/api/health", timeout=10.0).json()
    print("Health:", health)
    assert health["chroma"]["collection_name"] == "cjn_knowledge"
    assert health["chroma"]["document_count"] > 400

    chat_latencies: list[float] = []
    stream_ttfts: list[float] = []
    stream_totals: list[float] = []
    passed = 0

    for i, q in enumerate(QUESTIONS, 1):
        # 1. /api/chat
        t0 = time.perf_counter()
        r = httpx.post(f"{BASE_URL}/api/chat", json={"message": q, "session_id": f"smoke-{i}"}, timeout=20.0)
        dt = time.perf_counter() - t0
        chat_latencies.append(dt)
        assert r.status_code == 200, f"Q{i} HTTP {r.status_code}"
        data = r.json()
        ans = data.get("answer", "")
        assert ans and "**" not in ans and "##" not in ans

        # 2. /api/chat/stream on every 3rd question (10 streaming probes)
        if i % 3 == 0:
            ts0 = time.perf_counter()
            ttft = None
            streamed_tokens = []
            with httpx.stream("POST", f"{BASE_URL}/api/chat/stream", json={"message": q, "session_id": f"smoke-s-{i}"}, timeout=20.0) as sr:
                assert sr.status_code == 200
                for line in sr.iter_lines():
                    if line.startswith("data: "):
                        ev = json.loads(line[6:])
                        if ev.get("type") == "token":
                            if ttft is None:
                                ttft = time.perf_counter() - ts0
                            streamed_tokens.append(ev.get("token", ""))
            total_s = time.perf_counter() - ts0
            if ttft is not None:
                stream_ttfts.append(ttft)
            stream_totals.append(total_s)
            assert "".join(streamed_tokens).strip()

        passed += 1

    print(f"Smoke Test Passed: {passed}/{len(QUESTIONS)}")
    print(f"HTTP /api/chat P50={statistics.median(chat_latencies):.3f}s, Max={max(chat_latencies):.3f}s")
    print(f"SSE /api/chat/stream (10 probes) TTFT P50={statistics.median(stream_ttfts):.3f}s, Total P50={statistics.median(stream_totals):.3f}s")


if __name__ == "__main__":
    main()
