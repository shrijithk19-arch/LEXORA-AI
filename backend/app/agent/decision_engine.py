from .regex_faq_engine import recognize_question


def determine_next_action(text: str) -> dict[str, str | None]:
    result = recognize_question(text)
    category = result["category"]
    action_by_category = {
        "TRACK_ORDER": "request_order_id",
        "DELIVERY_TIME": "request_order_id",
        "DELIVERY_DELAY": "request_order_id",
        "CANCEL_ORDER": "request_order_id_for_cancellation",
        "REFUND_STATUS": "request_order_id_for_refund",
    }
    result["action"] = action_by_category.get(category, "answer_faq")
    return result
