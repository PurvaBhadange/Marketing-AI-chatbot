import os
import sys
import re
import yaml
from pathlib import Path
from typing import Any
import pypdf

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
CARDS_DIR = REPO_ROOT / "knowledge" / "answer_cards"
RAW_PAGES_DIR = REPO_ROOT / "knowledge" / "raw_pages"
SOURCE_DOCS_DIR = REPO_ROOT / "knowledge" / "source_docs"
AUDIT_REPORT_PATH = REPO_ROOT / "docs" / "test-reports" / "card_audit.md"

VALID_TYPES = {"PDF_STATED", "PDF_VISION", "LIVE_SITE", "NO_CONFIRMED_INFO", "ADVICE", "BOT_POLICY"}

def normalize_text_for_search(text: str) -> str:
    """Whitespace and punctuation normalized string for robust quote matching."""
    t = text.lower()
    # Normalize curved/smart quotes
    t = t.replace('“', '"').replace('”', '"').replace('’', "'").replace('‘', "'")
    # Remove colons and dashes for quote boundary resilience
    t = re.sub(r'[:\-–—]', ' ', t)
    # Collapse whitespace
    t = re.sub(r'\s+', ' ', t)
    return t.strip()

def extract_pdf_pages() -> dict[str, dict[int, str]]:
    """Extract page-by-page text from known source PDFs."""
    pdf_texts: dict[str, dict[int, str]] = {}
    if not SOURCE_DOCS_DIR.exists():
        return pdf_texts

    for pdf_file in SOURCE_DOCS_DIR.glob("*.pdf"):
        try:
            reader = pypdf.PdfReader(str(pdf_file))
            pdf_texts[pdf_file.name] = {
                i + 1: normalize_text_for_search(p.extract_text() or "")
                for i, p in enumerate(reader.pages)
            }
        except Exception as e:
            print(f"[WARN] Failed to read PDF {pdf_file.name}: {e}")
    return pdf_texts

def read_raw_pages() -> dict[str, str]:
    """Read saved raw and manual pages."""
    raw_texts: dict[str, str] = {}
    if not RAW_PAGES_DIR.exists():
        return raw_texts

    for path in RAW_PAGES_DIR.rglob("*"):
        if path.is_file() and path.suffix in [".txt", ".md", ".html"]:
            try:
                rel = str(path.relative_to(REPO_ROOT)).replace("\\", "/")
                raw_texts[rel] = normalize_text_for_search(path.read_text(encoding="utf-8"))
            except Exception as e:
                print(f"[WARN] Failed to read raw page {path}: {e}")
    return raw_texts

def check_card(card: dict[str, Any], card_file: Path, pdf_texts: dict[str, dict[int, str]], raw_texts: dict[str, str]) -> list[str]:
    """
    Validate a single answer card against strict grounding and type rules.
    Returns list of error messages (empty if valid).
    """
    errors = []
    card_id = card.get("id", card_file.stem)
    card_type = card.get("type")
    answer = card.get("answer", "")

    # 1. Type validation
    if not card_type or card_type not in VALID_TYPES:
        errors.append(f"Invalid or missing type: '{card_type}'. Must be one of {sorted(VALID_TYPES)}")
        return errors

    # 2. Markdown leak check
    for sym in ["**", "##", "```", "<u>"]:
        if sym in answer:
            errors.append(f"Answer contains raw markdown symbol '{sym}'")

    # 3. Type-specific checks
    if card_type in {"PDF_STATED", "PDF_VISION", "LIVE_SITE"}:
        evidence = card.get("evidence", [])
        if not evidence or not isinstance(evidence, list):
            errors.append(f"Type '{card_type}' requires non-empty evidence list")
        else:
            for idx, ev in enumerate(evidence, 1):
                src = ev.get("source", "").strip()
                quote = ev.get("quote", "").strip()

                if not src:
                    errors.append(f"Evidence #{idx} missing source")
                if not quote:
                    errors.append(f"Evidence #{idx} missing quote")
                    continue

                words = quote.split()
                if len(words) > 12:
                    errors.append(f"Evidence quote #{idx} too long ({len(words)} words > 12 words): '{quote}'")

                norm_quote = normalize_text_for_search(quote)
                found = False

                if card_type in {"PDF_STATED", "PDF_VISION"}:
                    # Match against PDF text
                    matched_doc = None
                    for pdf_name in pdf_texts:
                        if pdf_name in src or src in pdf_name or ("cjn" in src.lower() and "cjn" in pdf_name.lower()) or ("smart" in src.lower() and "smart" in pdf_name.lower()):
                            matched_doc = pdf_name
                            break

                    if not matched_doc:
                        errors.append(f"Source PDF '{src}' not found in knowledge/source_docs/")
                    else:
                        page_match = re.search(r"Page\s*(\d+)", src, re.I)
                        target_page = int(page_match.group(1)) if page_match else None
                        pages_dict = pdf_texts[matched_doc]

                        if target_page and target_page in pages_dict:
                            if norm_quote in pages_dict[target_page]:
                                found = True
                        if not found:
                            # Fallback: check across all pages of document
                            for p_num, p_text in pages_dict.items():
                                if norm_quote in p_text:
                                    found = True
                                    break

                        if not found:
                            errors.append(f"Quote not found in {matched_doc} (Page {target_page or 'all'}): '{quote}'")

                elif card_type == "LIVE_SITE":
                    # Check in saved raw pages
                    norm_src = src.replace("\\", "/")
                    if norm_src in raw_texts:
                        if norm_quote in raw_texts[norm_src]:
                            found = True
                    else:
                        for page_path, page_content in raw_texts.items():
                            if norm_quote in page_content:
                                found = True
                                break
                    if not found:
                        errors.append(f"Quote not found in saved page '{src}': '{quote}'")

    elif card_type == "NO_CONFIRMED_INFO":
        # Must not contain product claims
        low_ans = answer.lower()
        if "don't have confirmed" not in low_ans and "no confirmed" not in low_ans:
            errors.append("NO_CONFIRMED_INFO card must state 'I don't have confirmed details on that yet' or similar")
        if "http" not in answer and "smartcookie.in" not in answer and "cjnnow.com" not in answer:
            errors.append("NO_CONFIRMED_INFO card must point to an official website")
        if "ask the team" not in low_ans and "team" not in low_ans:
            errors.append("NO_CONFIRMED_INFO card should offer to contact/ask the team")

    elif card_type == "BOT_POLICY":
        low_ans = answer.lower()
        allowed_stances = [
            "i can't promise", "i cannot promise", "i cannot share", "i can't share",
            "this chatbot follows", "when i don't have", "as an ai", "i don't promise"
        ]
        if not any(phrase in low_ans for phrase in allowed_stances):
            errors.append(
                "BOT_POLICY card must be worded as bot stance (e.g., 'I can't promise...', 'I cannot share...', 'This chatbot...')"
            )

    elif card_type == "ADVICE":
        # Advice must contain general guidance without product claims
        for bad in ["smart cookie gives", "cjn offers a package of", "guaranteed job"]:
            if bad in answer.lower():
                errors.append(f"ADVICE card contains forbidden product claim '{bad}'")

    return errors

def verify_all_cards() -> tuple[int, int, list[dict[str, Any]]]:
    """Run verification across all cards and generate audit table."""
    pdf_texts = extract_pdf_pages()
    raw_texts = read_raw_pages()

    yaml_files = sorted(list(CARDS_DIR.glob("*.yaml")) + list(CARDS_DIR.glob("*.yml")))
    total_cards = len(yaml_files)
    passed_cards = 0
    audit_rows = []

    print(f"Loaded {len(pdf_texts)} source PDFs and {len(raw_texts)} saved pages.")
    print(f"Auditing {total_cards} cards in {CARDS_DIR}...\n")

    for fpath in yaml_files:
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                card = yaml.safe_load(f) or {}
        except Exception as e:
            audit_rows.append({
                "id": fpath.stem,
                "type": "CORRUPT",
                "status": "FAIL",
                "answer": "Failed to parse YAML",
                "quotes": "",
                "errors": [str(e)]
            })
            continue

        cid = card.get("id", fpath.stem)
        ctype = card.get("type", "UNKNOWN")
        ans = card.get("answer", "")
        ev_list = card.get("evidence", [])
        quotes_summary = "; ".join([f'"{e.get("quote", "")}" ({e.get("source", "")})' for e in ev_list]) if ev_list else "None"

        errors = check_card(card, fpath, pdf_texts, raw_texts)
        if not errors:
            passed_cards += 1
            audit_rows.append({
                "id": cid,
                "type": ctype,
                "status": "PASS",
                "answer": ans,
                "quotes": quotes_summary,
                "errors": []
            })
        else:
            audit_rows.append({
                "id": cid,
                "type": ctype,
                "status": "FAIL",
                "answer": ans,
                "quotes": quotes_summary,
                "errors": errors
            })

    # Write card_audit.md report
    AUDIT_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report_lines = [
        "# Answer Cards Verification & Audit Report",
        "",
        f"**Total Cards Audited**: {total_cards}  ",
        f"**Passed**: {passed_cards}  ",
        f"**Failed**: {total_cards - passed_cards}  ",
        f"**Pass Rate**: {(passed_cards / total_cards * 100.0) if total_cards else 0.0:.1f}%  ",
        "",
        "---",
        "",
        "## Comprehensive Audit Table",
        "",
        "| Card ID | Type | Status | Evidence Quote(s) & Source | Errors / Notes |",
        "|---|---|:---:|---|---|",
    ]

    for row in audit_rows:
        err_str = "<br>".join(row["errors"]) if row["errors"] else "Verified Grounded"
        safe_quotes = row["quotes"].replace("|", "\\|")
        report_lines.append(
            f"| `{row['id']}` | `{row['type']}` | {row['status']} | {safe_quotes} | {err_str} |"
        )

    AUDIT_REPORT_PATH.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"Audit report written to {AUDIT_REPORT_PATH}")
    print(f"Result: {passed_cards}/{total_cards} cards passed verification.")

    return passed_cards, total_cards, audit_rows

if __name__ == "__main__":
    passed, total, rows = verify_all_cards()
    if passed < total:
        print(f"\n[FAIL] {total - passed} cards failed verification. Inspect {AUDIT_REPORT_PATH}")
        sys.exit(1)
    else:
        print("\n[SUCCESS] All cards 100% verified against source evidence.")
        sys.exit(0)
