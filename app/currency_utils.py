"""Exact money parsing and formatting; internal amounts are integer paise."""

import re


def to_paise(value: str) -> int:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+\.[0-9]{2}", value):
        raise ValueError("amount must be a rupee string with two decimal places")
    whole, fraction = value.split(".")
    amount = int(whole) * 100 + int(fraction)
    if amount <= 0:
        raise ValueError("amount must be positive")
    return amount


def as_money(paise: int) -> str:
    sign = "-" if paise < 0 else ""
    whole, fraction = divmod(abs(paise), 100)
    return f"{sign}{whole}.{fraction:02d}"


def split_shares(amount: int, count: int) -> list[int]:
    """Allocate equal whole rupees, then up to ₹1 extra to each earlier name."""
    if count <= 0:
        raise ValueError("an expense needs participants")
    base = (amount // 100 // count) * 100
    remainder = amount - base * count
    shares = []
    for _ in range(count):
        extra = min(100, remainder)
        shares.append(base + extra)
        remainder -= extra
    return shares
