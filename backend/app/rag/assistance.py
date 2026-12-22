"""One bounded pass over the same reviewed workflows used by the widget."""
import json
import re

from backend.app.core.config import REPO_ROOT

GUIDE = json.loads((REPO_ROOT / "frontend/src/assistance.json").read_text(encoding="utf-8"))
WORDS = re.compile(r"\b(?:" + "|".join(map(re.escape, GUIDE["aliases"])) + r")\b", re.I)
RULES = [(r, re.compile(r["when"], re.I)) for r in GUIDE["rules"]]
EXCLUDE = re.compile(GUIDE["exclude"], re.I)


def rewrite(text):
    return WORDS.sub(lambda m: GUIDE["aliases"][m[0].lower()], text)


def assist(text, history):
    q = " ".join(text.lower().replace("’", "'").replace("é", "e").split()).rstrip("?.!।")
    if len(q) > 300 or EXCLUDE.search(q):
        return
    topic = history[-1].get("topic") if history else None
    for rule, pattern in RULES:
        if rule["after"] and topic not in rule["after"]:
            continue
        if not pattern.search(q):
            continue
        path, label = GUIDE["links"][rule["link"]]
        return {
            "answer": rule["answer"][0], "tier": "tier_assistance",
            "card_id": rule["id"], "topic": rule["topic"], "workflow": rule["kind"],
            "retrieved_ids": ["assistance:" + rule["id"]], "sources": ["https://cjnnow.com/" + path],
            "cta_id": "portal_" + rule["link"], "cta_label": label, "bridge": "",
            "follow_up_chips": rule["chips"], "guardrail_triggered": None,
        }
