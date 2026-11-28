import logging
import urllib.parse
from fastapi import APIRouter, HTTPException, Request, Depends, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.models.models import EventModel, RedirectClickModel
from backend.app.marketing.playbook import playbook

router = APIRouter()
logger = logging.getLogger(__name__)

# Strict allow-list of authorized destination hosts to prevent open redirects
ALLOWED_HOSTS = {
    "cjnnow.com",
    "www.cjnnow.com",
    "smartcookie.in",
    "www.smartcookie.in",
    "smartrewardsinc.com",
    "www.smartrewardsinc.com"
}

def is_allowed_destination(url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(url)
        if not parsed.scheme or parsed.scheme not in ["http", "https"]:
            return False
        host = parsed.netloc.lower().split(":")[0]  # strip port
        return host in ALLOWED_HOSTS
    except Exception:
        return False

def append_utm_parameters(base_url: str, path: str = "general", variant: str = "A") -> str:
    parsed = urllib.parse.urlparse(base_url)
    query_params = urllib.parse.parse_qs(parsed.query)

    query_params["utm_source"] = [settings.UTM_SOURCE]
    query_params["utm_medium"] = [settings.UTM_MEDIUM]
    query_params["utm_campaign"] = [path or settings.UTM_CAMPAIGN]
    query_params["utm_content"] = [variant or "default"]

    new_query = urllib.parse.urlencode(query_params, doseq=True)
    return urllib.parse.urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        new_query,
        parsed.fragment
    ))

@router.get("/r/{cta_id}")
async def handle_tracked_redirect(
    cta_id: str,
    variant: str = Query("A", pattern="^[A-Za-z0-9_-]+$"),
    path: str = Query("general", pattern="^[A-Za-z0-9_-]+$"),
    session_id: str | None = None,
    dest: str | None = None,
    db: AsyncSession | None = Depends(get_db)
):
    """
    Tracked outbound link redirect.
    1. Validates destination strictly against ALLOWED_HOSTS (no open redirect).
    2. Injects UTM tracking parameters.
    3. Logs cta_clicked event.
    4. Issues 307 temporary redirect.
    """
    target_url = None

    # Resolve from custom dest query or playbook
    if dest:
        if not is_allowed_destination(dest):
            raise HTTPException(status_code=400, detail="Invalid or unauthorized redirect destination.")
        target_url = dest
    else:
        cta_info = playbook.get_cta_details(cta_id, variant=variant)
        if cta_info and cta_info.get("destination_url"):
            target_url = cta_info["destination_url"]
        else:
            # Fallback to defaults
            if "smart_cookie" in cta_id:
                target_url = settings.SMARTCOOKIE_URL
            else:
                target_url = settings.CJN_URL

    if not is_allowed_destination(target_url):
        raise HTTPException(status_code=400, detail="Disallowed target host.")

    final_url = append_utm_parameters(target_url, path=path, variant=variant)

    # Log click event asynchronously if DB session is active
    if db is not None:
        try:
            click_record = RedirectClickModel(
                cta_id=cta_id,
                session_id=session_id,
                destination_url=final_url,
                variant=variant,
                path=path,
                product="Smart Cookie" if "smart_cookie" in cta_id else "CJN",
                utm_source=settings.UTM_SOURCE,
                utm_medium=settings.UTM_MEDIUM,
                utm_campaign=path,
                utm_content=variant
            )
            db.add(click_record)

            event = EventModel(
                session_id=session_id,
                event_type="cta_clicked",
                payload_json={
                    "cta_id": cta_id,
                    "variant": variant,
                    "path": path,
                    "destination": final_url
                }
            )
            db.add(event)
            await db.commit()
        except Exception as e:
            logger.warning(f"Could not persist redirect click: {e}")

    return RedirectResponse(url=final_url, status_code=307)
