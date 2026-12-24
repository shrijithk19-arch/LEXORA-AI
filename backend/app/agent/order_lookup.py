import json
from pathlib import Path
from typing import Any

from .regex_patterns import COMPILED_PATTERNS

ORDERS_FILE = Path(__file__).resolve().parents[1] / "data" / "orders.json"


def normalize_order_id(order_id: str) -> str:
    normalized = COMPILED_PATTERNS["ORDER_ID_NORMALIZATION"].sub("", order_id).upper()
    if normalized.startswith("ORD"):
        normalized = normalized[3:]
    return normalized


def lookup_order(order_id: str) -> dict[str, Any] | None:
    with ORDERS_FILE.open(encoding="utf-8") as orders_file:
        orders = json.load(orders_file)
    normalized = normalize_order_id(order_id)
    for order in orders:
        if str(order["order_id"]) == normalized:
            return order
    return None


def list_orders() -> list[dict[str, Any]]:
    with ORDERS_FILE.open(encoding="utf-8") as orders_file:
        return json.load(orders_file)


def update_order(order_id: str, changes: dict[str, Any]) -> dict[str, Any] | None:
    with ORDERS_FILE.open(encoding="utf-8") as orders_file:
        orders = json.load(orders_file)
    normalized = normalize_order_id(order_id)
    for index, order in enumerate(orders):
        if str(order["order_id"]) == normalized:
            orders[index].update(changes)
            with ORDERS_FILE.open("w", encoding="utf-8") as orders_file:
                json.dump(orders, orders_file, indent=2)
            return orders[index]
    return None


def is_cancellation_eligible(order: dict[str, Any]) -> bool:
    return (
        order["cancellation_status"] == "Not cancelled"
        and order["order_status"] not in {"Delivered", "Cancelled"}
    )


def is_return_eligible(order: dict[str, Any]) -> bool:
    return order["order_status"] == "Delivered"
