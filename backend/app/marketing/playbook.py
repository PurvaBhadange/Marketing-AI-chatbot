import yaml
from pathlib import Path
from typing import Any
from backend.app.core.config import settings

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PLAYBOOK_PATH = REPO_ROOT / "marketing" / "playbook.yaml"

class Playbook:
    """Loads and provides access to marketing personas, copy variants, bridges, and scoring rules."""

    def __init__(self, path: Path = PLAYBOOK_PATH):
        self.path = path
        self.data: dict[str, Any] = {}
        self.load()

    def load(self):
        if self.path.exists():
            with open(self.path, "r", encoding="utf-8") as f:
                self.data = yaml.safe_load(f) or {}
        else:
            self.data = {}

    @property
    def personas(self) -> dict[str, Any]:
        return self.data.get("personas", {})

    @property
    def opening(self) -> dict[str, Any]:
        return self.data.get("opening", {})

    @property
    def exploring(self) -> dict[str, Any]:
        return self.data.get("exploring", {})

    @property
    def ctas(self) -> dict[str, Any]:
        return self.data.get("ctas", {})

    @property
    def topic_to_cta(self) -> dict[str, str]:
        return self.data.get("topic_to_cta", {})

    @property
    def bridges(self) -> dict[str, Any]:
        return self.data.get("bridges", {})

    @property
    def cross_sells(self) -> dict[str, Any]:
        return self.data.get("cross_sells", {})

    @property
    def objections(self) -> dict[str, Any]:
        return self.data.get("objections", {})

    @property
    def lead_scoring(self) -> dict[str, Any]:
        return self.data.get("lead_scoring", {})

    @property
    def forbidden_claims(self) -> list[str]:
        return self.data.get("forbidden_claims", [])

    def resolve_destination_url(self, dest_key: str, fallback_key: str | None = None) -> str:
        """Resolve destination URL safely from settings with fallback."""
        url = getattr(settings, dest_key, "")
        if not url and fallback_key:
            url = getattr(settings, fallback_key, "")
        if not url:
            # Safe defaults
            if "SMARTCOOKIE" in dest_key:
                url = settings.SMARTCOOKIE_URL
            elif "CJN" in dest_key:
                url = settings.CJN_URL
        return url

    def get_cta_details(self, cta_id: str, variant: str = "A") -> dict[str, str] | None:
        cta_cfg = self.ctas.get(cta_id)
        if not cta_cfg:
            return None
        dest_key = cta_cfg.get("destination_key", "CJN_URL")
        raw_url = getattr(settings, dest_key, "")
        fallback_key = cta_cfg.get("fallback_destination_key")

        variants = cta_cfg.get("variants", {})
        label = variants.get(variant, variants.get("A", "Learn More"))
        note = ""

        if not raw_url:
            if cta_cfg.get("fallback_label"):
                label = cta_cfg["fallback_label"]
            final_url = self.resolve_destination_url(dest_key, fallback_key)
        else:
            final_url = raw_url
            if cta_cfg.get("note"):
                note = cta_cfg["note"]

        res = {
            "id": cta_id,
            "label": label,
            "variant": variant,
            "destination_url": final_url
        }
        if note:
            res["note"] = note
        return res

    def check_objection(self, query: str) -> dict[str, str] | None:
        q_lower = query.lower()
        for obj_key, obj_cfg in self.objections.items():
            for kw in obj_cfg.get("trigger_keywords", []):
                if kw in q_lower:
                    return {
                        "key": obj_key,
                        "answer": obj_cfg.get("answer", ""),
                        "status": obj_cfg.get("status", "VERIFIED")
                    }
        return None

    def calculate_score(self, actions: list[str], is_institution: bool = False) -> tuple[int, str]:
        weights = self.lead_scoring.get("weights", {})
        score = sum(weights.get(act, 0) for act in actions)
        if is_institution:
            score += weights.get("institution", 20)

        thresholds = self.lead_scoring.get("thresholds", {"hot": 60, "warm": 30, "cold": 0})
        if score >= thresholds.get("hot", 60):
            temp = "hot"
        elif score >= thresholds.get("warm", 30):
            temp = "warm"
        else:
            temp = "cold"
        return score, temp

# Global singleton instance
playbook = Playbook()
