import yaml
from pathlib import Path
from typing import Any
from backend.app.core.config import settings

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PLAYBOOK_PATH = REPO_ROOT / "marketing" / "playbook.yaml"
VALUE_PROPS_PATH = REPO_ROOT / "marketing" / "value_props.yaml"

class Playbook:
    """Loads and provides access to marketing personas, copy variants, bridges, value props, and scoring rules."""

    def __init__(self, path: Path = PLAYBOOK_PATH, value_props_path: Path = VALUE_PROPS_PATH):
        self.path = path
        self.value_props_path = value_props_path
        self.data: dict[str, Any] = {}
        self.value_props_data: dict[str, Any] = {}
        self.load()

    def load(self):
        if self.path.exists():
            with open(self.path, "r", encoding="utf-8") as f:
                self.data = yaml.safe_load(f) or {}
        else:
            self.data = {}

        if self.value_props_path.exists():
            with open(self.value_props_path, "r", encoding="utf-8") as vf:
                self.value_props_data = yaml.safe_load(vf) or {}
        else:
            self.value_props_data = {}

    @property
    def value_props(self) -> dict[str, Any]:
        return self.value_props_data.get("audiences", {})

    @property
    def topic_to_cta_table(self) -> dict[str, Any]:
        return self.value_props_data.get("topic_to_cta", {})

    def resolve_audience_key(self, role: str | None) -> str:
        if not role:
            return "fresher_job_seeker"
        r = role.lower().strip()
        if "final" in r or "graduat" in r or "senior" in r:
            return "final_year_student"
        elif "teacher" in r or "faculty" in r or "professor" in r:
            return "teacher"
        elif "college" in r or "tpo" in r or "admin" in r or "principal" in r:
            return "college_tpo"
        elif "employ" in r or "recruit" in r or "hr" in r:
            return "employer"
        elif "student" in r or "school" in r:
            return "active_student"
        return "fresher_job_seeker"

    def get_audience_value_props(self, role: str | None = None) -> list[str]:
        aud_key = self.resolve_audience_key(role)
        aud_info = self.value_props.get(aud_key, {})
        return aud_info.get("value_statements", [])

    def retrieve_playbook_entries(self, query: str, role: str | None = None) -> list[dict[str, Any]]:
        """
        Retrieve relevant value statements and objections for the context pack (A3).
        """
        entries = []
        aud_key = self.resolve_audience_key(role)
        vprops = self.get_audience_value_props(role)
        for idx, vp in enumerate(vprops[:2]):
            entries.append({
                "id": f"value_prop_{aud_key}_{idx+1}",
                "type": "value_prop",
                "text": vp
            })

        # Check for objection triggers in value_props.yaml
        q_lower = query.lower()
        objs = self.value_props_data.get("objections", {})
        for obj_k, obj_v in objs.items():
            if obj_k in q_lower or any(word in q_lower for word in obj_k.split("_")):
                entries.append({
                    "id": f"objection_{obj_k}",
                    "type": "objection",
                    "text": f"{obj_v.get('answer', '')} {obj_v.get('relevance', '')}"
                })
        return entries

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
