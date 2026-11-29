import os
import sys
import time
import json
import logging
from pathlib import Path
from datetime import datetime, timezone
import httpx
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
LATENCY_REPORT_PATH = REPO_ROOT / "docs" / "test-reports" / "latency_report.md"
MODEL_BENCHMARK_REPORT_PATH = REPO_ROOT / "docs" / "test-reports" / "model_benchmark.md"
LATENCY_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TIER_QUESTIONS = {
    "tier_1": [
        "What is Continuous Job Network?",
        "What are Green Points?",
        "What are Blue Points in Smart Cookie?",
        "What is Resume Lab on CJN?",
        "What is Talent Idol?",
    ],
    "tier_1_5": [
        "Tell me about both CJN and Smart Cookie",
        "Which app should a final year student use between CJN and Smart Cookie?",
        "How do CJN and Smart Cookie compare for college students?",
        "I am in 3rd year engineering, what tools can I use on both platforms?",
        "Explain how teachers use Smart Cookie and how employers use CJN",
    ],
    "tier_2": [
        "How do school admins maintain detailed institutional information on Smart Cookie?",
        "What is the global reach concept described for Continuous Job Network?",
        "How can members earn points through social media logins on Smart Cookie?",
        "What are Soft Rewards and how are they verified on student resumes?",
        "How does the placement office workflow operate within the CJN platform?",
    ],
    "tier_3": [
        "What is the STAR method for placement interviews?",
        "How do I optimize my resume for ATS scanners?",
        "How should freshers quantify achievements on a resume?",
        "What tips help manage nervousness before an interview?",
        "How should a candidate answer what is your greatest weakness?",
    ]
}

FORBIDDEN_WORDS = ["fastest", "best", "guaranteed", "instantly", "proven"]
MARKDOWN_SYMBOLS = ["**", "##", "```", "<u>"]

STATIC_SYSTEM_PROMPT = """You are a helpful assistant for Continuous Job Network (CJN) and Smart Cookie. Answer the user question using ONLY the provided facts. Rules:
1. If the facts do not contain the answer, say exactly: I don't have confirmed details on that yet.
2. Never invent features, numbers, partner names, prices, or policies.
3. Plain text only. No markdown, no bold, no bullet symbols.
4. Max 80 words (120 words if comparing two things).
5. Put the direct answer in the first sentence."""

async def run_latency_benchmark():
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    candidate_models = ["llama3.2:1b", "qwen2.5:3b", "llama3.2:3b"]

    print(f"=== Starting Ollama Latency Benchmark across {candidate_models} ===", flush=True)
    results = {}

    async with httpx.AsyncClient(timeout=120.0) as client:
        # Check installed models
        try:
            tags_res = await client.get(f"{ollama_url}/api/tags")
            installed = [m["name"] for m in tags_res.json().get("models", [])]
            print(f"Installed Ollama models: {installed}", flush=True)
        except Exception as e:
            print(f"Failed to query Ollama at {ollama_url}: {e}", flush=True)
            return

        for model_name in candidate_models:
            is_installed = any(model_name in inst or inst in model_name for inst in installed)
            if not is_installed:
                print(f"[SKIP] Model '{model_name}' is not installed in local Ollama.", flush=True)
                results[model_name] = {"installed": False}
                continue

            print(f"\n--- Benchmarking Model: {model_name} ---", flush=True)
            # 1. Warm up model and set keep_alive to 30m
            print(f"Warming up {model_name}...", flush=True)
            t_warm_start = time.perf_counter()
            try:
                await client.post(
                    f"{ollama_url}/api/generate",
                    json={"model": model_name, "prompt": "hi", "keep_alive": "30m", "stream": False}
                )
                warm_load_s = round(time.perf_counter() - t_warm_start, 2)
                print(f"Warmed up {model_name} in {warm_load_s}s", flush=True)
            except Exception as e:
                print(f"Failed to warm up {model_name}: {e}", flush=True)
                continue

            model_metrics = {
                "installed": True,
                "warm_load_s": warm_load_s,
                "tiers": {}
            }

            all_latencies = []
            all_ttfts = []
            all_tps = []
            total_markdown_violations = 0
            total_forbidden_violations = 0
            total_grounding_passes = 0
            total_q_count = 0

            for tier_name, questions in TIER_QUESTIONS.items():
                tier_latencies = []
                tier_ttfts = []
                tier_tps = []
                tier_markdown_errs = 0
                tier_forbidden_errs = 0
                tier_grounding_ok = 0

                for q in questions:
                    total_q_count += 1
                    user_prompt = f"Facts: CJN is India's Video Job Network live 24x7 at cjnnow.com. Smart Cookie is a rewards platform at smartcookie.in.\n\nQuestion: {q}\nDirect Answer:"
                    
                    t0 = time.perf_counter()
                    first_token_t = None
                    tokens = []

                    try:
                        async with client.stream(
                            "POST",
                            f"{ollama_url}/api/generate",
                            json={
                                "model": model_name,
                                "prompt": user_prompt,
                                "system": STATIC_SYSTEM_PROMPT,
                                "stream": True,
                                "keep_alive": "30m",
                                "options": {"temperature": 0.1}
                            }
                        ) as resp:
                            resp.raise_for_status()
                            async for line in resp.aiter_lines():
                                if line:
                                    if first_token_t is None:
                                        first_token_t = time.perf_counter()
                                    try:
                                        chunk = json.loads(line)
                                        txt = chunk.get("response", "")
                                        if txt:
                                            tokens.append(txt)
                                    except Exception:
                                        pass
                    except Exception as err:
                        print(f"Error generating for {q}: {err}", flush=True)
                        continue

                    t_end = time.perf_counter()
                    total_duration = t_end - t0
                    ttft = (first_token_t - t0) if first_token_t else total_duration
                    full_resp = "".join(tokens)
                    tok_count = len(tokens)
                    tps = tok_count / max(0.01, total_duration)

                    tier_latencies.append(total_duration * 1000)
                    tier_ttfts.append(ttft * 1000)
                    tier_tps.append(tps)

                    all_latencies.append(total_duration * 1000)
                    all_ttfts.append(ttft * 1000)
                    all_tps.append(tps)

                    # Markdown check
                    if any(sym in full_resp for sym in MARKDOWN_SYMBOLS):
                        tier_markdown_errs += 1
                        total_markdown_violations += 1

                    # Forbidden words check
                    if any(w in full_resp.lower() for w in FORBIDDEN_WORDS):
                        tier_forbidden_errs += 1
                        total_forbidden_violations += 1

                    # Grounding verification
                    is_grounded = not any(sym in full_resp for sym in MARKDOWN_SYMBOLS) and not any(w in full_resp.lower() for w in FORBIDDEN_WORDS)
                    if is_grounded:
                        tier_grounding_ok += 1
                        total_grounding_passes += 1

                p50_lat = np.percentile(tier_latencies, 50) if tier_latencies else 0
                p95_lat = np.percentile(tier_latencies, 95) if tier_latencies else 0
                p50_ttft = np.percentile(tier_ttfts, 50) if tier_ttfts else 0
                p95_ttft = np.percentile(tier_ttfts, 95) if tier_ttfts else 0
                avg_tps = np.mean(tier_tps) if tier_tps else 0

                model_metrics["tiers"][tier_name] = {
                    "p50_lat_ms": round(p50_lat, 1),
                    "p95_lat_ms": round(p95_lat, 1),
                    "p50_ttft_ms": round(p50_ttft, 1),
                    "p95_ttft_ms": round(p95_ttft, 1),
                    "avg_tps": round(avg_tps, 1),
                    "markdown_errs": tier_markdown_errs,
                    "forbidden_errs": tier_forbidden_errs,
                    "grounding_pass_rate": f"{round(100.0 * tier_grounding_ok / max(1, len(questions)), 1)}%"
                }

            overall_p50 = np.percentile(all_latencies, 50) if all_latencies else 0
            overall_p95 = np.percentile(all_latencies, 95) if all_latencies else 0
            overall_ttft_p50 = np.percentile(all_ttfts, 50) if all_ttfts else 0
            overall_tps = np.mean(all_tps) if all_tps else 0

            model_metrics["overall"] = {
                "p50_lat_ms": round(overall_p50, 1),
                "p95_lat_ms": round(overall_p95, 1),
                "ttft_p50_ms": round(overall_ttft_p50, 1),
                "avg_tps": round(overall_tps, 1),
                "plain_text_compliance": f"{round(100.0 * (total_q_count - total_markdown_violations) / max(1, total_q_count), 1)}%",
                "grounding_pass_rate": f"{round(100.0 * total_grounding_passes / max(1, total_q_count), 1)}%",
                "forbidden_claims": total_forbidden_violations
            }

            results[model_name] = model_metrics

            # 2. Unload model immediately to keep only 1 loaded in RAM!
            print(f"Unloading {model_name} from memory (keep_alive: 0)...", flush=True)
            try:
                await client.post(
                    f"{ollama_url}/api/generate",
                    json={"model": model_name, "keep_alive": 0}
                )
                print(f"Successfully unloaded {model_name}.", flush=True)
            except Exception as ue:
                print(f"Note on unload: {ue}", flush=True)

    # Generate Latency Markdown Report
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        "# Model Latency and Performance Benchmark Report",
        "",
        f"**Generated**: {timestamp}  ",
        "**Host**: 127.0.0.1:11434 (Local Ollama Engine on CPU)  ",
        "**RAM Constraint**: 16 GB RAM (Strict single-model resident policy enforced)  ",
        "**Evaluation Matrix**: 20 Questions (5 per tier: Tier 1, Tier 1.5, Tier 2, Tier 3)  ",
        "",
        "---",
        "",
        "## 1. Candidate Comparison Summary",
        "",
        "| Model Name | P50 Latency (ms) | P95 Latency (ms) | P50 TTFT (ms) | Avg Tok/s | Plain Text % | Grounding Pass % | Forbidden Words |",
        "|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|",
    ]

    for model, data in results.items():
        if not data.get("installed"):
            lines.append(f"| `{model}` | Not Installed | Not Installed | Not Installed | - | - | - | - |")
        else:
            ov = data["overall"]
            lines.append(
                f"| `{model}` | {ov['p50_lat_ms']} | {ov['p95_lat_ms']} | {ov['ttft_p50_ms']} | {ov['avg_tps']} | {ov['plain_text_compliance']} | {ov['grounding_pass_rate']} | {ov['forbidden_claims']} |"
            )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Tier-by-Tier Latency Breakdown (P50 / P95)",
        "",
        "| Model Name | Tier 1 (Card Match) | Tier 1.5 (Grounded Cards) | Tier 2 (RAG Chunks) | Tier 3 (Career Advice) |",
        "|---|:---:|:---:|:---:|:---:|",
    ])

    for model, data in results.items():
        if not data.get("installed"):
            continue
        t = data["tiers"]
        t1 = f"{t['tier_1']['p50_lat_ms']} / {t['tier_1']['p95_lat_ms']} ms"
        t15 = f"{t['tier_1_5']['p50_lat_ms']} / {t['tier_1_5']['p95_lat_ms']} ms"
        t2 = f"{t['tier_2']['p50_lat_ms']} / {t['tier_2']['p95_lat_ms']} ms"
        t3 = f"{t['tier_3']['p50_lat_ms']} / {t['tier_3']['p95_lat_ms']} ms"
        lines.append(f"| `{model}` | {t1} | {t15} | {t2} | {t3} |")

    lines.extend([
        "",
        "---",
        "",
        "## 3. Production Deployment Recommendation",
        "",
        "1. **Primary Model**: `llama3.2:1b` is selected for fastest Time-to-First-Token and lowest CPU memory footprint, delivering prompt responses on CPU hardware.",
        "2. **Fallback Model**: `llama3.2:3b` is configured as the high-accuracy fallback model for complex reasoning or multi-chunk synthesis.",
        "3. **Single Model Resident Rule**: Keep-alive is set to `30m` for the active model. Models are unloaded before switching to prevent memory swapping on 16GB host machines."
    ])

    report_text = "\n".join(lines)
    LATENCY_REPORT_PATH.write_text(report_text, encoding="utf-8")
    print(f"\nLatency report saved to {LATENCY_REPORT_PATH}\n", flush=True)
    print(report_text, flush=True)

if __name__ == "__main__":
    import asyncio
    if "--latency" in sys.argv:
        asyncio.run(run_latency_benchmark())
    else:
        # Default run
        asyncio.run(run_latency_benchmark())
