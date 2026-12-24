import re
from typing import Iterable


LANGUAGE_NAMES = {
    "en": "English",
    "ta": "Tamil",
    "kn": "Kannada",
    "hi": "Hindi",
    "te": "Telugu",
    "ml": "Malayalam",
}

LANGUAGE_ALIASES = {
    "english": "en", "en": "en", "tamil": "ta", "romanized tamil": "ta", "ta": "ta",
    "kannada": "kn", "romanized kannada": "kn", "kn": "kn",
    "hindi": "hi", "romanized hindi": "hi", "hi": "hi",
    "telugu": "te", "te": "te", "malayalam": "ml", "ml": "ml",
}

LANGUAGE_PATTERNS: dict[str, tuple[str, ...]] = {
    "en": (
        r"\b(where\s+is\s+my\s+order|i\s+want\s+(?:a\s+)?refund|payment\s+failed|thank\s+you|hello|cancel\s+my\s+order|track\s+(?:my\s+)?order)\b",
        r"\b(please|where|refund|payment|cancel|order|delivery|account|invoice|support)\b",
    ),
    "ta": (
        r"\b(ennoda|enoda|enakku|enga|irukku|illa|illai|venum|pannanum|pannunga|eppo|vandhu|kasu)\b",
        r"\b(order|ordar)\b.*\b(enga|irukku|varala|cancel|pannanum)\b",
        r"\b(vanakkam|nandri|romba\s+nandri)\b",
    ),
    "kn": (
        r"\b(nanna|nanage|ellide|beku|bandilla|madi|yavaga|illinda|dayavittu|hana)\b",
        r"\b(order|ordar)\b.*\b(ellide|beku|madi|bandilla|status)\b",
        r"\b(namaskara|dhanyavagalu|dhanyavaadagalu)\b",
    ),
    "hi": (
        r"\b(mera|mere|mujhe|kahan|kahaan|chahiye|nahi|nahin|kab|paisa|paise|karna|karo)\b",
        r"\b(order|ordar)\b.*\b(kahan|kahaan|cancel|radd|nahi|nahin)\b",
        r"\b(namaste|namaskar|dhanyavaad|dhanyavad)\b",
    ),
}

COMPILED_LANGUAGE_PATTERNS = {
    language: tuple(re.compile(pattern, re.IGNORECASE) for pattern in patterns)
    for language, patterns in LANGUAGE_PATTERNS.items()
}


def normalize_language(language: str | None) -> str | None:
    if not language:
        return None
    return LANGUAGE_ALIASES.get(language.strip().lower())


def _matches(text: str, language: str) -> list[str]:
    found: list[str] = []
    if language not in COMPILED_LANGUAGE_PATTERNS:
        return found
    for pattern in COMPILED_LANGUAGE_PATTERNS[language]:
        match = pattern.search(text)
        if match:
            found.append(match.group(0))
    return list(dict.fromkeys(found))


def detect_language_result(
    text: str,
    selected_language: str | None = None,
    manual_language: str | None = None,
    previous_language: str | None = None,
) -> dict[str, object]:
    normalized = re.sub(r"\s+", " ", text).strip()
    manual_code = normalize_language(manual_language)
    if manual_code:
        indicators = _matches(normalized, manual_code)
        return {
            "language": manual_code,
            "language_name": LANGUAGE_NAMES[manual_code],
            "confidence": "high",
            "matched_indicators": indicators,
            "detection_method": "manual",
        }

    scores = {language: 0 for language in LANGUAGE_NAMES}
    matched: dict[str, list[str]] = {language: [] for language in LANGUAGE_NAMES}
    for language in ("ta", "kn", "hi"):
        indicators = _matches(normalized, language)
        matched[language] = indicators
        scores[language] = len(indicators)

    # English is a fallback, never allowed to be decided by shared order/refund words.
    english_indicators = _matches(normalized, "en")
    matched["en"] = english_indicators
    has_regional_score = sum(scores[language] for language in ("ta", "kn", "hi"))
    if has_regional_score == 0:
        # Require at least one distinctive English phrase; otherwise use context only.
        explicit_english = bool(COMPILED_LANGUAGE_PATTERNS["en"][0].search(normalized))
        if explicit_english:
            scores["en"] = 2

    top = max(scores.values())
    winners = [language for language, score in scores.items() if score == top and score > 0]
    if len(winners) == 1:
        language = winners[0]
        if language == "en":
            confidence = "high" if top >= 2 else "medium"
        else:
            confidence = "high" if top >= 2 else "medium"
        return {
            "language": language,
            "language_name": LANGUAGE_NAMES[language],
            "confidence": confidence,
            "matched_indicators": matched[language],
            "detection_method": "regex",
        }

    previous_code = normalize_language(previous_language)
    if top == 0 and previous_code:
        return {
            "language": previous_code,
            "language_name": LANGUAGE_NAMES[previous_code],
            "confidence": "medium",
            "matched_indicators": [],
            "detection_method": "conversation_context",
        }

    # Genuine ambiguity: ask for clarification instead of guessing.
    return {
        "language": "en",
        "language_name": "English",
        "confidence": "low",
        "matched_indicators": [],
        "detection_method": "ambiguous",
    }


def detect_language(
    text: str,
    selected_language: str = "English",
    manual_language: str | None = None,
) -> tuple[str, str | None]:
    if manual_language:
        code = normalize_language(manual_language)
        if code:
            return LANGUAGE_NAMES[code], None
    result = detect_language_result(text, selected_language=selected_language)
    language = str(result["language"])
    return LANGUAGE_NAMES[language], None
