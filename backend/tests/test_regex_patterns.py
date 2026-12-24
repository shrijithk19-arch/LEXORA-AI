import sys
from pathlib import Path
from itertools import permutations

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agent.dialogue_manager import DialogueManager, analyze_message
from app.agent.entity_extractor import extract_entities
from app.agent.regex_faq_engine import recognize_question
from app.agent.regex_patterns import (
    COMPILED_PATTERNS,
    INTENT_PATTERN_NAMES,
    REGEX_PATTERNS,
    REGEX_TEST_EXAMPLES,
)
from app.agent.response_generator import FAQ_ANSWERS
from app.main import app
from app.agent.order_lookup import list_orders, lookup_order, normalize_order_id


@pytest.mark.parametrize("pattern_name", REGEX_PATTERNS)
def test_each_registered_pattern_has_matching_and_nonmatching_examples(pattern_name: str) -> None:
    positive_examples, negative_examples = REGEX_TEST_EXAMPLES[pattern_name]
    pattern = COMPILED_PATTERNS[pattern_name]
    matcher = (
        pattern.fullmatch
        if pattern_name in {"CONFIRMATION", "DECLINE"}
        else pattern.search
    )
    for example in positive_examples:
        assert matcher(example), f"{pattern_name} should match {example!r}"
    for example in negative_examples:
        assert not matcher(example), f"{pattern_name} should not match {example!r}"


@pytest.mark.parametrize("category", INTENT_PATTERN_NAMES)
def test_every_faq_category_has_a_response(category: str) -> None:
    examples = REGEX_TEST_EXAMPLES[INTENT_PATTERN_NAMES[category][0]][0]
    for example in examples:
        assert recognize_question(example)["category"] == category
    assert category in FAQ_ANSWERS


def test_matching_normalizes_whitespace_case_and_punctuation() -> None:
    result = recognize_question("  WHERE\tIS   MY order?! ")
    assert result["category"] == "TRACK_ORDER"
    assert result["pattern_name"] == "TRACK_ORDER"


def test_priority_prefers_cancellation_over_order_tracking() -> None:
    assert recognize_question("cancel my order status")["category"] == "CANCEL_ORDER"


def test_numeric_order_id_is_only_extracted_when_expected() -> None:
    assert extract_entities("1234")["order_id"] is None
    assert extract_entities("1234", expecting_order_id=True)["order_id"] == "1234"


def test_extracts_and_normalizes_email_phone_and_order_id() -> None:
    entities = extract_entities("ORD-10001 user@example.com +91 9876543210")
    assert entities["order_id"] == "ORD-10001"
    assert entities["email"] == "user@example.com"
    assert entities["phone"] == "+91 9876543210"


def test_tracking_returns_actual_json_order_record() -> None:
    manager = DialogueManager()
    ask = manager.respond("tracking-test", "Where is my order?")
    reply = manager.respond("tracking-test", "2345")
    assert ask["clarification_required"] is True
    assert "2345" in reply["response"]
    assert "Wireless Headphones" in reply["response"]
    assert "TRK2345" in reply["response"]


def test_invalid_order_id_keeps_conversation_waiting_for_valid_id() -> None:
    manager = DialogueManager()
    manager.respond("invalid-order", "track my order")
    invalid = manager.respond("invalid-order", "ORD99999")
    valid = manager.respond("invalid-order", "4567")
    assert invalid["clarification_required"] is True
    assert "couldn't find" in invalid["response"].lower()
    assert "Laptop Backpack" in valid["response"]


def test_cancellation_requires_confirmation_and_persists_update() -> None:
    from app.agent.order_lookup import lookup_order, update_order
    update_order("1234", {"order_status": "Shipped", "cancellation_status": "Not cancelled"})
    manager = DialogueManager()
    manager.respond("cancel-test", "cancel my order")
    confirmation_request = manager.respond("cancel-test", "1234")
    result = manager.respond("cancel-test", "yes")
    assert confirmation_request["clarification_required"] is True
    assert "would you like" in confirmation_request["response"].lower()
    assert "successfully cancelled" in result["response"].lower()
    assert lookup_order("1234")["order_status"] == "Cancelled"
    update_order("1234", {"order_status": "Shipped", "cancellation_status": "Not cancelled"})


def test_cancellation_decline_and_reset() -> None:
    manager = DialogueManager()
    manager.respond("reset-test", "cancel my order")
    manager.respond("reset-test", "1234")
    declined = manager.respond("reset-test", "no")
    assert "was not changed" in declined["response"].lower()

    manager.respond("reset-test", "track my order")
    manager.reset("reset-test")
    after_reset = manager.respond("reset-test", "2345")
    assert after_reset["category"] is None


def test_refund_uses_stored_order_information() -> None:
    manager = DialogueManager()
    manager.respond("refund-test", "refund status")
    reply = manager.respond("refund-test", "7890")
    assert "Processed" in reply["response"]


def test_fallback_is_returned_for_unmatched_message() -> None:
    result = analyze_message("What is the meaning of life?")
    assert result["category"] is None
    assert "happy to help" in result["response"]


def test_fastapi_endpoints_keep_expected_response_shapes() -> None:
    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/health").json()["status"] == "ok"
    prediction = client.post(
        "/api/v1/predict",
        json={"message": "hello", "conversation_id": "api-test"},
    ).json()
    assert prediction["category"] == "GREETING"
    assert "matched_pattern" in prediction and "entities" in prediction
    analysis = client.post(
        "/api/v1/nlp/analyze", json={"message": "hello"}
    ).json()
    assert analysis["pattern_name"] == "GREETING"
    reset = client.post(
        "/api/v1/conversation/reset", json={"conversation_id": "api-test"}
    ).json()
    assert reset["reset"] is True


def test_demo_database_contains_unique_required_orders() -> None:
    orders = list_orders()
    assert len(orders) >= 20
    ids = [order["order_id"] for order in orders]
    assert len(ids) == len(set(ids))
    required = {
        "1234": "Rahul",
        "2345": "Priya",
        "3456": "Arjun",
        "4567": "Ananya",
        "5678": "Karthik",
        "6789": "Sneha",
        "7890": "Rohan",
        "8901": "Meera",
        "9012": "Aditya",
        "1023": "Divya",
    }
    for order_id, customer in required.items():
        order = lookup_order(order_id)
        assert order is not None
        assert order["customer_name"] == customer
        assert lookup_order(f"ORD-{order_id}")["order_id"] == order_id


def test_multilingual_tracking_and_language_switch() -> None:
    manager = DialogueManager()
    tamil = manager.respond("language-test", "ennoda order enga irukku?")
    assert tamil["detected_language"] == "Tamil"
    tamil_id = manager.respond("language-test", "2345")
    assert "Priya" in tamil_id["response"]

    hindi = manager.respond("hindi-test", "mera order kahan hai")
    assert hindi["detected_language"] == "Hindi"
    kannada = manager.respond("kannada-test", "nanna order ellide")
    assert kannada["detected_language"] == "Kannada"


def test_all_24_digit_permutations_are_extracted_but_validated() -> None:
    candidate_ids = {"".join(permutation) for permutation in permutations("1234")}
    assert len(candidate_ids) == 24
    for candidate in candidate_ids:
        entities = extract_entities(candidate, expecting_order_id=True)
        assert entities["order_id"] == candidate
        if candidate != "1234":
            assert lookup_order(candidate) is None


def test_multiple_order_ids_are_returned_in_one_message() -> None:
    entities = extract_entities("Please compare 1234 and 2345.", expecting_order_id=True)
    assert entities["order_ids"] == ["1234", "2345"]


def test_product_lookup_uses_real_database_and_handles_misspelling() -> None:
    from app.agent.product_lookup import search_products
    exact = search_products("Wireless Headphones")
    partial = search_products("headphone")
    misspelled = search_products("headphons")
    assert exact and exact[0]["order_id"] == "2345"
    assert partial and partial[0]["product_name"] == "Wireless Headphones"
    assert misspelled


def test_follow_up_uses_previous_order_context() -> None:
    manager = DialogueManager()
    manager.respond("follow-up", "where is my order")
    result = manager.respond("follow-up", "2345")
    follow_up = manager.respond("follow-up", "What is its delivery status?")
    assert "2345" not in follow_up["response"] or "status" in follow_up["response"].lower()
    assert "In transit" in follow_up["response"]


def test_address_change_persists_after_confirmation() -> None:
    from app.agent.order_lookup import lookup_order, update_order
    original = lookup_order("1234")["delivery_address"]
    manager = DialogueManager()
    manager.respond("address-test", "change address")
    manager.respond("address-test", "1234")
    updated = manager.respond("address-test", "10 New Road, Bengaluru")
    assert updated["success"] is True
    assert lookup_order("1234")["delivery_address"] == "10 New Road, Bengaluru"
    update_order("1234", {"delivery_address": original})


def test_telugu_and_malayalam_language_selection() -> None:
    from app.main import app
    client = TestClient(app)
    telugu = client.post(
        "/api/v1/predict",
        json={"message":"meeku order","conversation_id":"telugu-test","selected_language":"Telugu"},
    ).json()
    malayalam = client.post(
        "/api/v1/predict",
        json={"message":"ente order evide","conversation_id":"malayalam-test","selected_language":"Malayalam"},
    ).json()
    assert telugu["detected_language"] == "Telugu"
    assert malayalam["detected_language"] == "Malayalam"
