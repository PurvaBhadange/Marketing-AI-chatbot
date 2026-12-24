import json
from pathlib import Path

import pytest

from backend.app.rag.manual import lookup

CASES = json.loads((Path(__file__).parents[1] / "frontend/tests/operations.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("question,expected", CASES)
def test_operating_procedure(question, expected):
    reply = lookup(question, [])
    assert reply and expected.lower() in reply["answer"].lower()
    assert reply["evidence"]
