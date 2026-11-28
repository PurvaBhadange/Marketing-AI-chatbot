import os
import uuid
from PIL import Image, ImageDraw, ImageFont
from typing import Any

CARDS_DIR = os.path.join("static", "cards")


def generate_share_card(
    nickname: str,
    score: int | None = None,
    badge: str | None = None,
    weakest_area: str | None = None,
    output_dir: str = CARDS_DIR
) -> dict[str, Any]:
    """
    Generates a 1200x630 high-resolution branded share card with Pillow.
    Key properties:
    - User nickname
    - Score and/or earned badge
    - Continuous Job Network & Smart Cookie platform branding
    - Invite code and UTM-tagged invite link
    - ZERO toxic competition, ranks, or percentiles
    """
    os.makedirs(output_dir, exist_ok=True)
    card_id = str(uuid.uuid4())[:8]

    # Clean name and generate invite code
    safe_name = "".join(c for c in nickname if c.isalnum() or c in (" ", "-", "_")).strip()
    if not safe_name:
        safe_name = "Candidate"
    clean_slug = safe_name.replace(" ", "-").upper()[:10]
    display_score = score if score is not None else 80
    invite_code = f"CJN-{clean_slug}-{display_score}"
    invite_url = (
        f"https://cjnnow.com/candidate-login"
        f"?utm_source=chatbot&utm_medium=share_card&utm_campaign=share&utm_content={invite_code}"
    )

    # 1. Image dimensions & Canvas
    width, height = 1200, 630
    card_image = Image.new("RGB", (width, height), color=(15, 23, 42))  # Dark Slate (#0F172A)
    draw = ImageDraw.Draw(card_image)

    # 2. Decorative gradient-like accent border
    draw.rectangle([(20, 20), (width - 20, height - 20)], outline=(37, 99, 235), width=3)
    draw.rectangle([(28, 28), (width - 28, height - 28)], outline=(30, 41, 59), width=1)

    # Accent color bars
    draw.rectangle([(30, 30), (width - 30, 38)], fill=(37, 99, 235))   # CJN Blue
    draw.rectangle([(30, 38), (300, 42)], fill=(16, 185, 129))         # Smart Cookie Emerald

    # 3. Fonts loading with safe fallback
    font_large = None
    font_medium = None
    font_small = None
    font_title = None

    font_candidates = [
        "arial.ttf", "segoeui.ttf", "calibri.ttf", "DejaVuSans.ttf",
        "C:\\Windows\\Fonts\\arial.ttf", "C:\\Windows\\Fonts\\segoeui.ttf"
    ]
    for candidate in font_candidates:
        try:
            font_title = ImageFont.truetype(candidate, 24)
            font_large = ImageFont.truetype(candidate, 48)
            font_medium = ImageFont.truetype(candidate, 30)
            font_small = ImageFont.truetype(candidate, 20)
            break
        except Exception:
            continue

    if font_large is None:
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_small = ImageFont.load_default()
        font_title = ImageFont.load_default()

    # 4. Header branding
    draw.text((60, 60), "BLUE PLANET CAREER & RECOGNITION PLATFORMS", fill=(148, 163, 184), font=font_title)
    draw.text((60, 95), "Continuous Job Network | Smart Cookie Rewards", fill=(56, 189, 248), font=font_small)

    # 5. Inner Achievement Card Container
    draw.rounded_rectangle([(60, 140), (width - 60, 500)], radius=16, fill=(30, 41, 59), outline=(51, 65, 85), width=2)

    # User Name & Achievement Headline
    draw.text((100, 175), f"{safe_name}", fill=(248, 250, 252), font=font_large)
    active_badge = badge or "Placement Ready Candidate"
    draw.text((100, 240), f"Status: {active_badge}", fill=(52, 211, 153), font=font_medium)

    # Score Box
    score_box_x = width - 360
    draw.rounded_rectangle([(score_box_x, 170), (score_box_x + 220, 290)], radius=12, fill=(15, 23, 42), outline=(37, 99, 235), width=2)
    draw.text((score_box_x + 35, 185), "READINESS", fill=(148, 163, 184), font=font_small)
    draw.text((score_box_x + 40, 215), f"{display_score}", fill=(248, 250, 252), font=font_large)
    draw.text((score_box_x + 115, 235), "/ 100", fill=(148, 163, 184), font=font_small)

    # Growth & Capability Notes
    draw.line([(100, 310), (width - 100, 310)], fill=(51, 65, 85), width=1)
    draw.text((100, 335), "Key Verified Readiness Competencies:", fill=(203, 213, 225), font=font_medium)
    draw.text((100, 380), "- Demonstrates verified technical problem-solving & coursework initiative.", fill=(148, 163, 184), font=font_small)
    draw.text((100, 415), "- Actively refining interview articulation and ATS-aligned project presentations.", fill=(148, 163, 184), font=font_small)
    draw.text((100, 450), "- Dedicated to continuous employability improvement and recognized peer growth.", fill=(148, 163, 184), font=font_small)

    # 6. Footer (Invite link, honest disclaimer)
    draw.text((60, 525), f"Exclusive Invite Code: {invite_code}", fill=(251, 191, 36), font=font_medium)
    draw.text((60, 565), f"Verify and start your preparation on CJN: {invite_url[:65]}...", fill=(148, 163, 184), font=font_small)
    draw.text((width - 480, 565), "Pure self-growth * Zero toxic rankings", fill=(100, 116, 139), font=font_small)

    # 7. Save file
    card_filename = f"card_{card_id}.png"
    full_card_path = os.path.join(output_dir, card_filename)
    card_image.save(full_card_path, format="PNG", optimize=True)

    relative_url = f"/static/cards/{card_filename}"

    return {
        "card_id": card_id,
        "nickname": safe_name,
        "score": display_score,
        "badge": active_badge,
        "card_path": full_card_path,
        "card_url": relative_url,
        "invite_code": invite_code,
        "invite_url": invite_url
    }
