import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agent.dialogue_manager import DialogueManager
from app.agent.response_generator import generate_response
from app.language.language_detector import detect_language_result


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Where is my order?", "en"),
        ("ennoda order enga irukku?", "ta"),
        ("nanna order ellide?", "kn"),
        ("mera order kahan hai?", "hi"),
        ("enakku refund venum", "ta"),
        ("nanage refund beku", "kn"),
        ("mujhe refund chahiye", "hi"),
        ("I want a refund", "en"),
        ("order cancel pannanum", "ta"),
        ("mera order cancel karo", "hi"),
    ],
)
def test_required_language_examples(text: str, expected: str) -> None:
    result = detect_language_result(text)
    assert result["language"] == expected


@pytest.mark.parametrize(
    ("language_code", "greeting"),
    [
        ("en", "Hello"),
        ("ta", "Vanakkam"),
        ("kn", "Namaskara"),
        ("hi", "Namaste"),
    ],
)
def test_greeting_response_language(language_code: str, greeting: str) -> None:
    assert generate_response("GREETING", language_code).startswith(greeting)


def test_kannada_tracking_follow_up_and_cancellation_decline() -> None:
    manager = DialogueManager()
    ask = manager.respond("kn-flow", "nanna order ellide?")
    assert ask["language_code"] == "kn"
    assert "order ID" in ask["response"]

    details = manager.respond("kn-flow", "2345")
    assert details["language_code"] == "kn"
    assert "Wireless Headphones" in details["response"]

    cancel = manager.respond("kn-flow", "cancel madi")
    assert cancel["language_code"] == "kn"
    confirmation = manager.respond("kn-flow", "2345")
    assert confirmation["action"] == "awaiting_cancellation_confirmation"
    decline = manager.respond("kn-flow", "beda")
    assert decline["language_code"] == "kn"
    assert "cancel" in decline["response"].lower() or "niroadhiside" in decline["response"].lower()
