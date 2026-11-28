import pytest
from backend.app.rag.verify_cards import verify_all_cards

def test_all_answer_cards_verified():
    """Ensure all answer cards are 100% verified against source evidence and rules."""
    passed, total, rows = verify_all_cards()
    assert total >= 60, f"Expected at least 60 answer cards, found {total}"
    assert passed == total, f"Expected all cards to pass verification, but {total - passed} failed"
