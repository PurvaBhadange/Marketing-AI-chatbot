import datetime
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.app.models.models import GamificationModel

DAILY_CHALLENGES = [
    {
        "day_index": 0,  # Monday
        "theme": "STAR Interview Warmup",
        "question": "Quick Drill: What does the 'A' in the STAR behavioral interview framework represent?",
        "options": ["Action you took", "Analysis of market", "Attendance record", "Application deadline"],
        "correct_option": "Action you took",
        "tip": "Always focus on the specific actions YOU personally led or executed."
    },
    {
        "day_index": 1,  # Tuesday
        "theme": "Resume Precision",
        "question": "Which action verb creates the strongest impression on a fresher tech resume?",
        "options": ["Architected and deployed", "Worked on", "Helped with", "Was involved in"],
        "correct_option": "Architected and deployed",
        "tip": "Use strong, measurable action verbs that convey direct ownership."
    },
    {
        "day_index": 2,  # Wednesday
        "theme": "Logical Aptitude",
        "question": "If an algorithm runs in O(N log N) time, which common sorting technique does it most likely represent?",
        "options": ["Merge Sort", "Bubble Sort", "Insertion Sort", "Linear Search"],
        "correct_option": "Merge Sort",
        "tip": "Merge Sort and Heap Sort consistently achieve O(N log N) worst-case time complexity."
    },
    {
        "day_index": 3,  # Thursday
        "theme": "Placement Strategy",
        "question": "What is the recommended primary focus when entering a candidate Group Discussion?",
        "options": ["Listen actively and structure ideas constructively", "Speak loudly and uninterrupted", "Disagree with everyone", "Wait until the last minute"],
        "correct_option": "Listen actively and structure ideas constructively",
        "tip": "Evaluators score clarity, collaborative listening, and structured synthesis."
    },
    {
        "day_index": 4,  # Friday
        "theme": "Smart Cookie Recognition",
        "question": "In Smart Cookie company write-ups, what kind of points do students award to thank teachers for guidance?",
        "options": ["ThankQ Points (Blue Points)", "Cash Vouchers", "Debit Points", "Attendance Points"],
        "correct_option": "ThankQ Points (Blue Points)",
        "tip": "According to Smart Cookie company materials, ThankQ points celebrate faculty mentorship."
    },
    {
        "day_index": 5,  # Saturday
        "theme": "Communication Agility",
        "question": "How long should a standard fresher 'Tell me about yourself' elevator pitch typically last?",
        "options": ["60 to 90 seconds", "5 to 10 minutes", "15 seconds", "30 minutes"],
        "correct_option": "60 to 90 seconds",
        "tip": "Keep your introduction focused on who you are, what you built, and why you are excited for this role."
    },
    {
        "day_index": 6,  # Sunday
        "theme": "Growth Reflection",
        "question": "What is the most effective way to address a technical question you don't know during an interview?",
        "options": ["Admit what you know, explain how you would reason through it", "Pretend you know and guess randomly", "Stay completely silent", "Blame your college professor"],
        "correct_option": "Admit what you know, explain how you would reason through it",
        "tip": "Hiring teams value honest self-awareness and problem-solving methodology over fake certainty."
    }
]


def get_daily_challenge(date_str: str | None = None) -> dict[str, Any]:
    """
    Returns the daily challenge question for the given date (default today).
    """
    if date_str:
        try:
            dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            dt = datetime.date.today()
    else:
        dt = datetime.date.today()

    day_idx = dt.weekday()  # 0 = Monday, 6 = Sunday
    challenge = DAILY_CHALLENGES[day_idx % len(DAILY_CHALLENGES)]

    return {
        "date": dt.strftime("%Y-%m-%d"),
        "day_name": dt.strftime("%A"),
        "theme": challenge["theme"],
        "question": challenge["question"],
        "options": challenge["options"],
        "tip": challenge["tip"]
    }


def calculate_streak(last_active_date: str | None, current_date: str) -> tuple[int, bool]:
    """
    Calculates streak progression based on local user dates (YYYY-MM-DD).
    Returns (new_streak_days, is_streak_incremented).
    """
    if not last_active_date:
        return 1, True

    try:
        last_dt = datetime.datetime.strptime(last_active_date, "%Y-%m-%d").date()
        curr_dt = datetime.datetime.strptime(current_date, "%Y-%m-%d").date()
    except ValueError:
        return 1, True

    diff = (curr_dt - last_dt).days

    if diff == 0:
        # Same day activity, maintain streak
        return 1, False
    elif diff == 1:
        # Exactly consecutive day! Streak continues
        return 2, True
    else:
        # Broken streak
        return 1, True


async def record_user_activity(
    session_id: str,
    user_date: str,
    activity_type: str,
    db: AsyncSession | None = None
) -> dict[str, Any]:
    """
    Records daily user activity, updates streaks, points, and unlocks milestone badges.
    """
    points_award = 20
    badge_unlocked = None

    if db is not None:
        stmt = select(GamificationModel).where(GamificationModel.session_id == session_id)
        result = await db.execute(stmt)
        record = result.scalar_one_or_none()

        if not record:
            streak = 1
            badges = ["Day 1 Explorer"]
            total_points = points_award
            record = GamificationModel(
                session_id=session_id,
                points=total_points,
                streak_days=streak,
                last_active_date=user_date,
                badges_json=badges
            )
            db.add(record)
            badge_unlocked = "Day 1 Explorer"
        else:
            prev_streak = record.streak_days
            new_streak, incremented = calculate_streak(record.last_active_date, user_date)
            streak = (prev_streak + 1) if incremented else prev_streak
            record.streak_days = streak
            record.last_active_date = user_date
            record.points += points_award
            total_points = record.points

            badges = list(record.badges_json or [])
            if streak >= 3 and "3-Day Consistency" not in badges:
                badges.append("3-Day Consistency")
                record.points += 30
                badge_unlocked = "3-Day Consistency"
            if streak >= 7 and "7-Day Habit Builder" not in badges:
                badges.append("7-Day Habit Builder")
                record.points += 50
                badge_unlocked = "7-Day Habit Builder"
            record.badges_json = badges

        await db.commit()
    else:
        # Mocked fallback for sandbox or DB offline
        streak = 1
        total_points = 20
        badges = ["Day 1 Explorer"]
        badge_unlocked = "Day 1 Explorer"

    return {
        "session_id": session_id,
        "date": user_date,
        "streak_days": streak,
        "points": total_points,
        "badges": badges,
        "badge_unlocked": badge_unlocked,
        "message": f"Activity recorded! You're on a {streak}-day streak with {total_points} learning points."
    }
