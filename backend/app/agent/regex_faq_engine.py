import re

from .regex_patterns import (
    COMPILED_PATTERNS,
    INTENT_PATTERN_NAMES,
    INTENT_PATTERNS,
    REGEX_PATTERNS,
)

CATEGORY_PRIORITY = (
    "CANCEL_ORDER",
    "ORDER_STATUS",
    "PAYMENT_FAILURE",
    "DELIVERY_DELAY",
    "REFUND_STATUS",
    "TRACK_ORDER",
    "DELIVERY_TIME",
    "ADDRESS_CHANGE",
    "DELETE_ACCOUNT",
    "CREATE_ACCOUNT",
    "RETURN_POLICY",
    "PAYMENT_METHODS",
    "INVOICE",
    "CONTACT_SUPPORT",
    "NEWSLETTER",
    "PRODUCT_REVIEW",
    "COMPLAINT",
    "THANK_YOU",
    "GOODBYE",
    "ORDER_STATUS",
    "GREETING",
)


def normalize_whitespace(text: str) -> str:
    return COMPILED_PATTERNS["WHITESPACE"].sub(" ", text).strip()


def recognize_question(text: str, language: str | None = None) -> dict[str, str | None]:
    normalized = normalize_whitespace(text)
    language_codes = {"English": "en", "Tamil": "ta", "Kannada": "kn", "Hindi": "hi"}
    language_code = language_codes.get(language or "", "en")
    ordered_languages = [language_code] + [code for code in ("en", "ta", "kn", "hi") if code != language_code]

    for code in ordered_languages:
        for category in CATEGORY_PRIORITY:
            for pattern_text in INTENT_PATTERNS.get(code, {}).get(category, ()):
                match = re.search(pattern_text, normalized, re.IGNORECASE)
                if match:
                    compatibility_name = category if code == "en" else f"{code.upper()}_{category}"
                    return {
                        "category": category,
                        "pattern_name": compatibility_name,
                        "pattern": pattern_text,
                        "intent": category,
                        "language": code,
                        "matched_text": match.group(0),
                        "match_found": "true",
                    }

    # Compatibility fallback for the existing registered patterns.
    for category in CATEGORY_PRIORITY:
        for pattern_name in INTENT_PATTERN_NAMES[category]:
            if COMPILED_PATTERNS[pattern_name].search(normalized):
                return {
                    "category": category,
                    "pattern_name": pattern_name,
                    "pattern": REGEX_PATTERNS[pattern_name],
                    "intent": category,
                    "language": language_code,
                    "matched_text": COMPILED_PATTERNS[pattern_name].search(normalized).group(0),
                    "match_found": "true",
                }
    return {
        "category": None,
        "pattern_name": None,
        "pattern": None,
        "intent": None,
        "language": language_code,
        "matched_text": None,
        "match_found": "false",
    }
