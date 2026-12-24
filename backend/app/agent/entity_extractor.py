from .regex_patterns import COMPILED_PATTERNS


def extract_entities(text: str, expecting_order_id: bool = False) -> dict[str, object]:
    prefixed_matches = [match.group(0) for match in COMPILED_PATTERNS["ORDER_ID"].finditer(text)]
    numeric_matches = (
        [match.group(0) for match in COMPILED_PATTERNS["NUMERIC_ORDER_ID"].finditer(text)]
        if expecting_order_id
        else []
    )
    order_matches = prefixed_matches + numeric_matches
    unique_order_matches = list(dict.fromkeys(order_matches))
    order_match = unique_order_matches[0] if unique_order_matches else None
    email_match = COMPILED_PATTERNS["EMAIL"].search(text)
    phone_match = COMPILED_PATTERNS["INDIAN_PHONE"].search(text)

    return {
        "order_id": order_match,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "order_ids": unique_order_matches,
    }
