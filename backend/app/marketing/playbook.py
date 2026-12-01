from pathlib import Path
from typing import Any
import yaml
from backend.app.core.config import settings

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PLAYBOOK_PATH = REPO_ROOT / "marketing" / "playbook.yaml"
VALUE_PROPS_PATH = REPO_ROOT / "marketing" / "value_props.yaml"


class Playbook:
    """Loads and provides access to CJN personas, copy variants, bridges, value props, and scoring rules."""

    def __init__(self, path: Path = PLAYBOOK_PATH, value_props_path: Path = VALUE_PROPS_PATH):
        self.path = path
        self.value_props_path = value_props_path
        self.data: dict[str, Any] = {}
        self.value_props_data: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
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

    def resolve_audience_key(self, role: str | None) -> str:
        if not role:
            return "candidate"
        r = role.lower().strip()
        if any(k in r for k in ("college", "tpo", "admin", "principal", "faculty", "teacher")):
            return "college"
        if any(k in r for k in ("employ", "recruit", "hr", "company")):
            return "employer"
        return "candidate"

    def get_audience_value_props(self, role: str | None = None) -> list[str]:
        aud_key = self.resolve_audience_key(role)
        aud_info = self.value_props.get(aud_key, {})
        raw_vps = aud_info.get("value_statements", [])
        out: list[str] = []
        for item in raw_vps:
            if isinstance(item, dict):
                txt = str(item.get("text", "")).strip()
                if txt:
                    out.append(txt)
            elif isinstance(item, str) and item.strip():
                out.append(item.strip())
        return out

    def retrieve_playbook_entries(self, query: str, role: str | None = None) -> list[dict[str, Any]]:
        """Retrieve relevant Section 10.1 value statements for the context pack."""
        aud_key = self.resolve_audience_key(role)
        vprops = self.get_audience_value_props(role)
        entries: list[dict[str, Any]] = []
        for idx, vp in enumerate(vprops[:3]):
            entries.append({
                "id": f"value_prop_{aud_key}_{idx + 1}",
                "type": "value_prop",
                "text": vp,
            })
        return entries

    @property
    def personas(self) -> dict[str, Any]:
        return self.data.get("personas", {})

    @property
    def opening(self) -> dict[str, Any]:
        return self.data.get("opening", {})

    @property
    def ctas(self) -> dict[str, Any]:
        return self.data.get("ctas", {})

    @property
    def bridges(self) -> dict[str, Any]:
        return self.data.get("bridges", {})

    @property
    def lead_scoring(self) -> dict[str, Any]:
        return self.data.get("lead_scoring", {})

    @property
    def forbidden_claims(self) -> list[str]:
        return self.data.get("forbidden_claims", [])

    def resolve_destination_url(self, dest_key: str, fallback_key: str | None = None) -> str:
        """Resolve destination URL safely from settings with fallback to CJN_URL."""
        url = getattr(settings, dest_key, "") or ""
        if not url and fallback_key:
            url = getattr(settings, fallback_key, "") or ""
        if not url:
            url = settings.CJN_URL
        return url

    def get_cta_details(self, cta_id: str, variant: str = "A") -> dict[str, str] | None:
        cta_cfg = self.ctas.get(cta_id)
        if not cta_cfg:
            cta_cfg = self.ctas.get("candidate_signup")
            if not cta_cfg:
                return None
            cta_id = "candidate_signup"
        dest_key = cta_cfg.get("destination_key", "CJN_URL")
        fallback_key = cta_cfg.get("fallback_destination_key", "CJN_URL")
        variants = cta_cfg.get("variants", {})
        label = variants.get(variant, variants.get("A", "Watch live"))
        final_url = self.resolve_destination_url(dest_key, fallback_key)
        res = {
            "id": cta_id,
            "label": label,
            "variant": variant,
            "destination_url": final_url,
        }
        if cta_cfg.get("action_type"):
            res["action_type"] = str(cta_cfg["action_type"])
        if cta_cfg.get("lead_type"):
            res["lead_type"] = str(cta_cfg["lead_type"])
        return res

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


playbook = Playbook()
