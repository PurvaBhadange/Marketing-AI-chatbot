import json
import logging
from typing import Any
from backend.app.core.normalizer import normalize_text
from backend.app.llm.ollama import ollama_client

logger = logging.getLogger(__name__)

APTITUDE_QUESTIONS = [
    {
        "id": "apt_1",
        "topic": "Quantitative Reasoning",
        "question": "A train 120 meters long passes a telegraph post in 6 seconds. What is the speed of the train in km/h?",
        "options": {
            "A": "60 km/h",
            "B": "72 km/h",
            "C": "80 km/h",
            "D": "90 km/h"
        },
        "correct_option": "B",
        "explanation": "Speed = Distance / Time = 120m / 6s = 20 m/s. Converting to km/h: 20 * (18 / 5) = 72 km/h."
    },
    {
        "id": "apt_2",
        "topic": "Pattern & Logical Coding",
        "question": "In a certain code, 'CAREER' is written as 'DBSFFS'. How is 'TALENT' written in that same code?",
        "options": {
            "A": "UBMFOU",
            "B": "UBMFPU",
            "C": "UAMFOU",
            "D": "VCNGPU"
        },
        "correct_option": "A",
        "explanation": "Each letter is shifted forward by 1 in alphabetical sequence: T->U, A->B, L->M, E->F, N->O, T->U."
    },
    {
        "id": "apt_3",
        "topic": "Time & Work",
        "question": "If 5 team members can complete a software module in 12 days, how many days will 6 members take at the same work pace?",
        "options": {
            "A": "8 days",
            "B": "10 days",
            "C": "11 days",
            "D": "14 days"
        },
        "correct_option": "B",
        "explanation": "Total person-days = 5 * 12 = 60 person-days. With 6 members: 60 / 6 = 10 days."
    },
    {
        "id": "apt_4",
        "topic": "Number Series",
        "question": "What is the next number in this sequence: 3, 7, 15, 31, 63, ...?",
        "options": {
            "A": "95",
            "B": "125",
            "C": "127",
            "D": "129"
        },
        "correct_option": "C",
        "explanation": "The pattern is (previous number * 2) + 1. Therefore: (63 * 2) + 1 = 126 + 1 = 127."
    },
    {
        "id": "apt_5",
        "topic": "Critical Reasoning",
        "question": "Statement: 'All candidates who crack top technical rounds prepare structured mock interviews.' Does this imply that preparing structured mock interviews guarantees cracking the round?",
        "options": {
            "A": "Yes, definitely guaranteed",
            "B": "No, it is a necessary preparation step but not a standalone guarantee",
            "C": "Yes, if the interview is longer than 30 minutes",
            "D": "Cannot be deduced from logic"
        },
        "correct_option": "B",
        "explanation": "Affirming the consequent is a logical fallacy. Mock preparation is an essential attribute of successful candidates, not an unconditional guarantee."
    }
]

INTERVIEW_QUESTION = {
    "id": "interview_conflict",
    "prompt": "Tell me about a time you faced a difficult technical blocker or interpersonal disagreement during a team project. How did you resolve it?",
    "rubric": "Evaluates STAR framework: Situation/Context, Task/Challenge, Action/Resolution, Result/Learning. Looks for ownership, collaboration, and clear articulation."
}


def score_aptitude_challenge(question_id: str, user_answer: str) -> dict[str, Any]:
    """
    Pure Python deterministic scoring for Aptitude Quiz questions.
    User answer can be option letter ('A', 'B', 'C', 'D') or text matching option.
    """
    q_data = next((q for q in APTITUDE_QUESTIONS if q["id"] == question_id), None)
    if not q_data:
        # Fallback to first question if unknown
        q_data = APTITUDE_QUESTIONS[0]

    norm_answer = user_answer.strip().upper()
    correct_opt = q_data["correct_option"]
    correct_text = q_data["options"][correct_opt]

    is_correct = (norm_answer == correct_opt or norm_answer == correct_text.upper() or norm_answer.startswith(correct_opt))
    score = 100 if is_correct else 0

    if is_correct:
        feedback = f"Spot on! {q_data['explanation']}"
        tip = "Great logical clarity. Maintain this methodical pace during company aptitude rounds."
    else:
        feedback = f"Not quite. The correct answer is ({correct_opt}) {correct_text}. {q_data['explanation']}"
        tip = "Focus on breaking down rate, work, and pattern relationships step-by-step."

    return {
        "question_id": q_data["id"],
        "is_correct": is_correct,
        "score": score,
        "correct_option": correct_opt,
        "correct_text": correct_text,
        "feedback": feedback,
        "tip": tip
    }


async def evaluate_interview_answer(answer: str) -> dict[str, Any]:
    """
    Evaluates a candidate's mock interview behavioral response.
    Attempts structured JSON evaluation via local Ollama; gracefully falls back to
    deterministic rubric scoring if Ollama is unavailable or times out.
    """
    trimmed = answer.strip()
    word_count = len(trimmed.split())

    if word_count < 10:
        return {
            "score": 35,
            "feedback": "Your response is very brief. In interviews, hiring panels look for a concrete story describing the context, your specific action, and the outcome.",
            "tip": "Use the STAR method: Situation (what happened), Task (what was your responsibility), Action (what exact steps did you take), Result (what was the measurable outcome or learning)."
        }

    # Attempt evaluation with Ollama client
    system_prompt = (
        "You are an expert technical interviewer and placement coach at Blue Planet InfoSolutions. "
        "Evaluate the candidate's answer to the behavioral interview prompt: "
        "'Tell me about a time you faced a difficult technical blocker or interpersonal disagreement during a team project. How did you resolve it?'\n\n"
        "Score the response from 0 to 100 based on:\n"
        "1. STAR structure (Situation, Task, Action, Result)\n"
        "2. Personal ownership and constructive teamwork\n"
        "3. Specificity of technical or interpersonal resolution\n\n"
        "Respond ONLY with a JSON object in this exact schema:\n"
        "{\n"
        '  "score": <integer between 40 and 95>,\n'
        '  "feedback": "<2-3 sentences of constructive evaluation>",\n'
        '  "tip": "<1 clear actionable interview tip>"\n'
        "}"
    )

    try:
        raw_res = await ollama_client.generate(
            prompt=f"Candidate Answer:\n{trimmed}",
            system_prompt=system_prompt,
            format_json=True
        )
        data = json.loads(raw_res)
        score = int(data.get("score", 70))
        score = max(30, min(100, score))
        return {
            "score": score,
            "feedback": normalize_text(str(data.get("feedback", "Good practical example showing collaborative effort."))),
            "tip": normalize_text(str(data.get("tip", "Structure your answer explicitly using Situation, Task, Action, and Result.")))
        }
    except Exception as e:
        logger.warning("Ollama interview evaluation fallback triggered: %s", e)
        # Deterministic code scoring fallback
        return _deterministic_interview_scoring(trimmed, word_count)


def _deterministic_interview_scoring(answer: str, word_count: int) -> dict[str, Any]:
    """
    Deterministic code fallback that inspects keyword indicators and structure.
    """
    if word_count < 10:
        return {
            "score": 35,
            "feedback": "Your response is very brief. In interviews, hiring panels look for a concrete story describing the context, your specific action, and the outcome.",
            "tip": "Use the STAR method: Situation (what happened), Task (what was your responsibility), Action (what exact steps did you take), Result (what was the measurable outcome or learning)."
        }

    lower = answer.lower()
    score = 50

    # Length bonuses
    if word_count >= 30:
        score += 10
    if word_count >= 60:
        score += 10

    # Indicator checks for STAR framework
    has_situation = any(k in lower for k in ["project", "assignment", "team", "college", "deadline", "bug", "issue"])
    has_action = any(k in lower for k in ["i decided", "i took", "i researched", "i discussed", "we met", "solved", "fixed", "implemented"])
    has_result = any(k in lower for k in ["result", "finally", "completed", "learned", "succeeded", "delivered", "outcome"])

    if has_situation:
        score += 5
    if has_action:
        score += 10
    if has_result:
        score += 5

    score = min(90, max(45, score))

    if score >= 75:
        feedback = "Strong demonstration of personal ownership and constructive conflict resolution. Your example clearly highlights problem-solving under pressure."
        tip = "To make it even stronger, quantify the final result (e.g., 'we delivered 2 days ahead of schedule' or 'resolved the test failures')."
    else:
        feedback = "Good initial start. Hiring managers appreciate seeing more emphasis on the specific actions you personally took to resolve the blocker."
        tip = "Try structuring your answer with the STAR framework: Situation -> Task -> Action -> Result."

    return {
        "score": score,
        "feedback": feedback,
        "tip": tip
    }
