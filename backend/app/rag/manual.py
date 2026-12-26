"""Retrieve only reviewed, public passages from the two CJN manuals."""
from functools import lru_cache
import json
import math
from collections import Counter
import re

from backend.app.core.config import REPO_ROOT

DATA = json.loads((REPO_ROOT / "frontend/src/manual.json").read_text(encoding="utf-8"))


def pattern(s):
    return re.compile(r"\b(?:" + s + r")\b", re.I)


SAFE_PHRASES = [(pattern(key), value) for key, value in DATA["safePhrases"].items()]
CARDS = DATA["cards"]
RULES = [(c, [pattern(s) for s in c["concepts"]]) for c in CARDS]
ALIASES = pattern("|".join(DATA["aliases"]))
SKIP = pattern(DATA["skip"])
ADVICE = pattern(DATA["advice"])
JOB_INTENT = pattern(DATA["jobIntent"])
COMPARISON = pattern(DATA["comparison"])


def normalize(text):
    text = text.lower().replace("é", "e").replace("-", " ").replace("/", " ")
    return ALIASES.sub(lambda m: DATA["aliases"][m[0]], " ".join(text.split()))


def guidance(q, history):
    if not (ADVICE.search(q) or JOB_INTENT.search(q)) or pattern(DATA["nonStudent"]).search(q) or re.search("employer|our college|hiring manager|remember|what are my skills", q):
        return
    turns = [normalize(m["content"]) for m in history if m["role"] == "user"][-5:]
    profile = q
    def has_profile(text):
        return any(pattern(goal + "|" + skills.replace(",", "|")).search(text)
                   for _, goal, skills, _, _ in DATA["tracks"])

    if not has_profile(q):
        profile += " " + next((t for t in reversed(turns)
                               if not pattern(DATA["nonStudent"]).search(t) and has_profile(t)), "")
    best = 0
    result = None
    for name, goal, skills, example, advanced in DATA["tracks"]:
        skills = skills.split(",")
        known = [s for s in skills if pattern(s).search(profile)]
        score = len(known) + (20 if pattern(goal).search(q) else 10 if pattern(goal).search(profile) else 0)
        if score <= best:
            continue
        best = score
        step = " and ".join([s for s in skills if s not in known][:2]) or advanced
        start = "With " + ", ".join(known) + ", try " if known else "Explore "
        lead = f"One direction · {start}{name}."
        if JOB_INTENT.search(q):
            lead = f"Search in CJN Browse Jobs · Try {DATA['roleSearch'][name]}. Check eligibility on each listing."
        result = (f"{lead}\nLearn next · {step}. Compare two listings in Browse Jobs to check demand."
                  f"\nTry it · As a small project, {example}. Add a demo in My Projects and use Find a Mentor for feedback.")
    if result and pattern(DATA["feature"]).search(q) and not re.search("learn|upskill|new skill", q):
        return result.split("\n")[0] + "\n" + result.split("\n")[-1] + " Approved projects appear in Project Showcase."
    if not result and pattern(DATA["cse"]).search(q):
        return DATA["foundation"]
    if not result and not re.search("student|candidate|fresher", q) and re.search("skill|which feature|what feature|learn|upskill|study", q):
        return "Which role interests you, and which two skills do you already use? Compare two listings in Browse Jobs for a shared requirement."
    return result


@lru_cache(maxsize=1)
def vectors():
    from .embeddings import embedding_service
    return embedding_service.embed_texts([c["title"] + ". " + c["body"] for c in CARDS])


COMMON = set("what which where when from with does your this that help have should would about they show jobs candidate college alumni employer students open choose select could".split())


def keywords(text):
    return set(re.findall(r"[a-z]{4,}", normalize(text))) - COMMON


TERMS = [keywords(c["title"] + " " + c["body"]) for c in CARDS]
IDF = {w: math.log(len(CARDS) / n) for w, n in Counter(w for ts in TERMS for w in ts).items()}


def semantic_match(q):
    """Require lexical evidence and a margin over the runner-up."""
    from .embeddings import embedding_service
    words = keywords(q)
    overlaps = [terms & words for terms in TERMS]
    if max(map(len, overlaps)) < 2:
        return
    ranked = sorted(((sum(IDF[w] for w in hit), i) for i, hit in enumerate(overlaps)), reverse=True)
    score, winner = ranked[0]
    if score > 7 and score > ranked[1][0] + 1 and len(overlaps[winner]) >= max(3, len(words) / 2):
        return CARDS[winner]
    scores = vectors() @ embedding_service.embed_query(q)
    second, first = scores.argsort()[-2:]
    if scores[first] >= .57 and scores[first] - scores[second] >= .055 and len(overlaps[first]) >= 2:
        return CARDS[first]


TV = json.loads((REPO_ROOT / "frontend/src/tv.json").read_text(encoding="utf-8"))


def channel_guide(q):
    if not re.search(TV["intent"], q):
        return
    filters = TV["filters"]
    category = next((k for k in filters if k != "All" and k.lower() in q), "All")
    ids = [i for i, (_, topic) in enumerate(TV["channels"]) if re.search(topic, q)]
    number = re.search(r"channel\s*(?:number|no\.?)?\s*#?(\d+)", q)
    if number:
        ids = [i for i in filters["All"] if str(i) == (number[1].lstrip("0") or "0")]
    else:
        ids = ids or filters[category]
    lines = [TV["timingNotice"][0]] if re.search(TV["timing"], q) else []
    if len(ids) == len(TV["channels"]):
        lines.append(TV["heading"][0])
    if not ids:
        lines.append(TV["missing"][0])
    for i in ids:
        groups = [name for name, numbers in filters.items() if name != "All" and i in numbers]
        suffix = " (" + " / ".join(groups) + ")" if groups else ""
        lines.append(f"- {i} · {TV['channels'][i][0]}{suffix}")
    lines.append(TV["instructions"][0])
    return {
        "answer": "\n".join(lines), "tier": "tier_manual", "card_id": "tv_guide",
        "retrieved_ids": ["tv_guide"], "sources": ["https://cjnnow.com/live"],
        "cta_id": "tv_guide", "cta_label": "Open CJN TV", "bridge": "",
        "follow_up_chips": ["Campus channels", "Corporate channels", "Preparation channels"],
        "guardrail_triggered": None,
    }


CAMPUS = pattern(DATA["campusSpeaker"])
EMPLOYER = pattern(DATA["employerSpeaker"])
OTHER = pattern(DATA["otherSpeaker"])
FOLLOW = pattern(DATA["campusFollow"])


def campus_context(q, history):
    if re.search(r"\b(our|my|a|tier-?\d+)\s+college\b|\btpo\b|\bcampus drive|\bplacement cell", q):
        return True
    if OTHER.search(q):
        return False
    if CAMPUS.search(q):
        return True
    if FOLLOW.search(q):
        for turn in reversed(history[-6:]):
            if turn["role"] != "user":
                continue
            previous = normalize(turn["content"])
            if OTHER.search(previous):
                return False
            if CAMPUS.search(previous):
                return True
    return False


def lookup(query, history, *, semantic=False):
    q = re.sub(r"\b(draft|write|compose) ((?:an? )?(?:employer )?)email\b", r"\1 \2message", normalize(query))
    q = q.rstrip("?.!")
    # The API has a dedicated Talent Parade overview. Reserve editor instructions
    # for setup and format questions, including comparisons with JD Show.
    if q == "what is talent parade":
        return
    for expression, replacement in SAFE_PHRASES:
        q = expression.sub(replacement, q)
    if COMPARISON.search(q) and not SKIP.search(q):
        return {
            "answer": DATA["whyCjn"], "tier": "tier_manual", "card_id": "whyCjn",
            "retrieved_ids": ["whyCjn"], "sources": ["https://cjnnow.com/live"],
            "cta_id": "tv_guide", "cta_label": "Open CJN TV", "bridge": "",
            "follow_up_chips": ["How do I upload my project?", "How can I find a mentor?"],
            "guardrail_triggered": None,
        }
    if SKIP.search(q):
        return
    if guide := channel_guide(q):
        return guide
    campus = campus_context(q, history or [])
    tip = None if campus else guidance(q, history)
    speaker = "campus" if campus else "employer" if EMPLOYER.search(q) else ""
    matches = [c for c, tests in RULES if all(t.search(q) for t in tests)]
    ids = {c["id"] for c in matches}
    exclude = {c["id"] for c in CARDS if (campus and c["role"] == "employer")
               or c.get("speaker", speaker) != speaker}
    for card_id in ids - exclude:
        exclude.update(DATA["suppress"].get(card_id, []))
    if any(c["role"] == "group" and c["id"] not in exclude for c in matches):
        exclude.add("school")
    if pattern(DATA["nonEmployer"]).search(q):
        exclude.add("employerIntro")
    if pattern(DATA["nonStudent"]).search(q):
        exclude.add("student")
    if "alumPost" in ids or pattern(DATA["nonPost"]).search(q):
        exclude.add("post")
    matches = [c for c in matches if c["id"] not in exclude]
    if len(matches) > 1:
        matches = [c for c in matches if c["id"] not in ("employerIntro", "alumniIntro")]
    if len(matches) > 1 or tip:
        matches = [c for c in matches if c["id"] != "student"]
    if not matches and not tip:
        subject = re.sub(r"^(?:tell me about|explain|what is|what are|how does) (?:the )?", "", q).removesuffix(" work")
        extra = next((c for c in CARDS if normalize(c["title"]) == subject), None)
        if not extra and semantic:
            extra = semantic_match(q)
        if extra and extra["id"] not in exclude:
            matches = [extra]
        else:
            return
    role = next((c["role"] for c in matches if c["role"] != "all"), "candidate" if tip else "all")
    action = next((c for c in matches if "destination" in c), {})
    destination = action.get("destination", role)
    label = action.get("label", "Explore CJN" if role == "all" else f"Open {role} portal")
    parts = ([tip] if tip else []) + [c["title"] + " · " + c["body"] for c in matches]
    refs = (["P97, 107, 114"] if tip else []) + [c["pages"] for c in matches]
    return {
        "answer": "\n".join(parts), "tier": "tier_manual", "card_id": matches[0]["id"] if matches else "skills",
        "retrieved_ids": ["manual:" + ref for ref in refs],
        "sources": ["https://cjnnow.com/" + DATA["portals"][destination]],
        "cta_id": "portal_" + destination, "cta_label": label,
        "bridge": "", "follow_up_chips": (["Draft an employer email", "How do I schedule a campus drive?"]
                            if any(c["id"] == "outreach" for c in matches) else DATA["suggest"].get(role, [])),
        "guardrail_triggered": None, "evidence": refs,
    }
