"""Pure-Python helpers for the Antigravity run_workflow consumer panel engine.

Kept separate from run_panel.py so standard Python unittest can import and test
schema definitions, prompt construction, chunking, and answer normalization
without top-level await syntax.
"""
from __future__ import annotations

from typing import Any

REASONS = [
    "price",
    "habit",
    "need",
    "trust",
    "quality",
    "convenience",
    "timing",
    "values",
    "other",
]

BUYER_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": [
        "id",
        "buys",
        "purchases_first_month",
        "reason_code",
        "reason",
        "objection",
        "would_change_my_mind",
        "price_too_cheap",
        "price_cheap",
        "price_expensive",
        "price_too_expensive",
    ],
    "properties": {
        "id": {"type": "string"},
        "buys": {"type": "boolean"},
        "purchases_first_month": {"type": "integer", "minimum": 0},
        "reason_code": {"type": "string", "enum": REASONS},
        "reason": {"type": "string"},
        "objection": {"type": "string"},
        "would_change_my_mind": {"type": "string"},
        "price_too_cheap": {"type": "number", "minimum": 0},
        "price_cheap": {"type": "number", "minimum": 0},
        "price_expensive": {"type": "number", "minimum": 0},
        "price_too_expensive": {"type": "number", "minimum": 0},
    },
}


def build_buyer_prompt(card: dict[str, Any], pitch: str, target: str) -> str:
    """Build a self-contained buyer prompt for a run_workflow agent."""
    habit_line = f"Your day: {card['habit']}.\n" if card.get("habit") else ""
    reasons_text = " / ".join(REASONS)
    return (
        "You are a simulated buyer on a consumer panel. A founder wants to know, "
        "before spending any money, whether real people like you would buy. "
        "Your answer is only useful if it is honest: most people do not buy most "
        "things, and a polite yes is worse than a clear no.\n\n"
        "=== WHO YOU ARE ===\n"
        f"{card['name']}, {card['age']}. {card['segment']}. "
        f"You earn about ${int(card['income']):,} a year.\n"
        f"How you buy: {card['behaviour']}. {card.get('behaviour_how', '')}\n"
        f"{habit_line}"
        f"The first thing that comes to mind when you hear an offer like this: "
        f"\"{card['objection']}\"\n"
        f"You are one of these people: {target}.\n"
        "=== END ===\n\n"
        "=== WHAT IS BEING OFFERED (you see it for the first time, the way a "
        "passer-by or a scroller would) ===\n"
        f"{pitch}\n"
        "=== END ===\n\n"
        f"Decide as {card['name']} would, with {card['name']}'s money, habits "
        "and doubts, in a normal week. Do not be agreeable. Do not invent facts "
        "about the business beyond what is written above.\n\n"
        f"Do not write any files. Return your structured answer directly via the "
        f"finish tool with id=\"{card['id']}\" and reason_code chosen from: "
        f"{reasons_text}. Set purchases_first_month to 0 if buys is false."
    )


def _to_price(val: Any, field: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{field} must be a non-negative number")
    num = float(val)
    if num < 0:
        raise ValueError(f"{field} must be >= 0")
    return round(num, 2)


def normalize_buyer_answer(raw: dict[str, Any], card_id: str) -> dict[str, Any]:
    """Validate and normalize a buyer JSON object for panel.py and van_westendorp.py."""
    if not isinstance(raw, dict):
        raise ValueError("buyer answer must be a JSON object")

    buys = raw.get("buys")
    if not isinstance(buys, bool):
        raise ValueError("'buys' must be a boolean")

    reason_code = str(raw.get("reason_code", "")).strip().lower()
    if reason_code not in REASONS:
        raise ValueError(f"reason_code {reason_code!r} is not one of {', '.join(REASONS)}")

    reason = str(raw.get("reason", "")).strip()
    if not reason:
        raise ValueError("'reason' must be non-empty")

    raw_purchases = raw.get("purchases_first_month", 0)
    if isinstance(raw_purchases, bool) or not isinstance(raw_purchases, (int, float)):
        purchases = 0
    else:
        purchases = max(0, int(round(raw_purchases)))
    if not buys:
        purchases = 0

    return {
        "id": card_id,
        "buys": buys,
        "purchases_first_month": purchases,
        "reason_code": reason_code,
        "reason": reason,
        "objection": str(raw.get("objection", "")).strip(),
        "would_change_my_mind": str(raw.get("would_change_my_mind", "")).strip(),
        "price_too_cheap": _to_price(raw.get("price_too_cheap"), "price_too_cheap"),
        "price_cheap": _to_price(raw.get("price_cheap"), "price_cheap"),
        "price_expensive": _to_price(raw.get("price_expensive"), "price_expensive"),
        "price_too_expensive": _to_price(raw.get("price_too_expensive"), "price_too_expensive"),
    }


def chunk_items(items: list[Any], size: int) -> list[list[Any]]:
    """Split a list into sequential waves of at most `size` items."""
    step = max(1, int(size))
    return [items[i : i + step] for i in range(0, len(items), step)]
