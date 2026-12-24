import re

from .order_lookup import list_orders


def _levenshtein(left: str, right: str) -> int:
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for row, left_char in enumerate(left, 1):
        current = [row]
        for column, right_char in enumerate(right, 1):
            current.append(
                min(
                    current[-1] + 1,
                    previous[column] + 1,
                    previous[column - 1] + (left_char != right_char),
                )
            )
        previous = current
    return previous[-1]


def search_products(query: str) -> list[dict[str, object]]:
    normalized = re.sub(r"[^a-z0-9]+", " ", query.lower()).strip()
    if not normalized:
        return []
    matches: list[dict[str, object]] = []
    seen: set[str] = set()
    for order in list_orders():
        product = str(order["product_name"]).lower()
        product_normalized = re.sub(r"[^a-z0-9]+", " ", product).strip()
        product_tokens = set(product_normalized.split())
        query_tokens = set(normalized.split())
        exact = normalized in product_normalized
        partial = bool(query_tokens & product_tokens)
        best_distance = min(
            (_levenshtein(normalized, product_part) for product_part in product_normalized.split()),
            default=99,
        )
        typo_match = len(normalized) >= 5 and best_distance <= 2
        if (exact or partial or typo_match) and order["order_id"] not in seen:
            seen.add(order["order_id"])
            matches.append(order)
    return matches
