"""Turn a spoken or written Indian amount into rupees.

Prisma's inverse text normalization already writes "do lakh" as ₹2,00,000
when format=transcribe. This parser also reads the words, so a typed memory
can be searched before any audio exists.
"""

from __future__ import annotations

import re

from yaad.letters import to_latin

_NUMBERS = {
    "ek": 1,
    "one": 1,
    "do": 2,
    "two": 2,
    "teen": 3,
    "three": 3,
    "char": 4,
    "chaar": 4,
    "four": 4,
    "paanch": 5,
    "panch": 5,
    "five": 5,
    "chhe": 6,
    "che": 6,
    "chhah": 6,
    "six": 6,
    "saat": 7,
    "sat": 7,
    "seven": 7,
    "aath": 8,
    "aat": 8,
    "eight": 8,
    "nau": 9,
    "nine": 9,
    "das": 10,
    "ten": 10,
    "bees": 20,
    "twenty": 20,
    "pachaas": 50,
    "pachas": 50,
    "pachhas": 50,
    "fifty": 50,
    "sau": 100,
    "hundred": 100,
    "dedh": 1.5,
    "dhai": 2.5,
}

_UNITS = {
    "crore": 10_000_000,
    "crores": 10_000_000,
    "lakh": 100_000,
    "lakhs": 100_000,
    "lac": 100_000,
    "lacs": 100_000,
    "hazaar": 1_000,
    "hazar": 1_000,
    "hajaar": 1_000,
    "thousand": 1_000,
    "sau": 100,
    "hundred": 100,
}

_MODIFIERS = {"paune": -0.25, "pauna": -0.25, "sawa": 0.25, "sava": 0.25}

_NUMBER_ALT = "|".join(sorted(_NUMBERS, key=len, reverse=True))
_UNIT_ALT = "|".join(sorted(set(_UNITS), key=len, reverse=True))
_MOD_ALT = "|".join(_MODIFIERS)
_WORD_AMOUNT = re.compile(
    rf"\b(?:({_MOD_ALT})\s+)?(\d+(?:\.\d+)?|{_NUMBER_ALT})\s+({_UNIT_ALT})\b",
    re.IGNORECASE,
)
_FIGURE = re.compile(r"(?:₹|rs\.?)\s*([0-9][0-9,]*)", re.IGNORECASE)
_INDIAN = re.compile(r"\b\d{1,3}(?:,\d{2})*,\d{3}\b")


def format_inr(amount: int) -> str:
    """Indian grouping: 200000 -> 2,00,000."""
    sign = "-" if amount < 0 else ""
    digits = str(abs(int(amount)))
    if len(digits) <= 3:
        return sign + digits
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.append(head[-2:])
        head = head[:-2]
    if head:
        groups.append(head)
    return sign + ",".join(reversed(groups)) + "," + tail


def parse_amount(text: str) -> int | None:
    """Return rupees, or None when the memory has no amount."""
    if not text:
        return None
    text = to_latin(text)
    figure = _FIGURE.search(text)
    if figure:
        return int(figure.group(1).replace(",", ""))
    indian = _INDIAN.search(text)
    if indian:
        return int(indian.group(0).replace(",", ""))
    spoken = _WORD_AMOUNT.search(text.lower())
    if not spoken:
        return None
    modifier, raw_number, unit = spoken.group(1), spoken.group(2), spoken.group(3)
    if raw_number.replace(".", "", 1).isdigit():
        number = float(raw_number)
    else:
        number = _NUMBERS[raw_number.lower()]
    if modifier:
        number = number + _MODIFIERS[modifier.lower()]
    return int(round(number * _UNITS[unit.lower()]))
