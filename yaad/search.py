"""Rank the practice index from a spoken memory.

This is the local ranker. It is not Evon. The screen says so. When the Evon
weights are on a machine that can serve them, yaad.evon is the only file that
should start returning ranks, and only under its own name.
"""

from __future__ import annotations

import re

from yaad.amounts import parse_amount
from yaad.letters import to_latin
from yaad.records import RECORDS

_LIFE = ("agent", "policy", "bima", "beema", "insurance", "jeevan", "lic")
_BANK = ("bank", "fd", "deposit", "passbook", "khata", "branch")
_FUND = ("mutual", "folio", "sip", "fund")

_MIN_NAME = 28
_MIN_SCORE = 60
_QUESTION_GAP = 10


def _norm(text: str) -> str:
    text = text.lower().replace("'", "")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _has_word(text: str, word: str) -> bool:
    return re.search(rf"\b{re.escape(word.lower())}\b", text) is not None


def _name_score(record: dict, text: str) -> int:
    best = 0
    for name in [record["person"], *record.get("aliases", [])]:
        cleaned = _norm(name)
        if _has_word(text, cleaned) or f" {cleaned} " in f" {text} ":
            # Multi-word names are phrases, not single words.
            if re.search(rf"\b{re.escape(cleaned)}\b", text):
                best = max(best, 40)
                continue
        tokens = cleaned.split()
        hits = sum(1 for token in tokens if re.search(rf"\b{re.escape(token)}\b", text))
        if hits == 0:
            continue
        partial = int(28 * hits / len(tokens))
        if hits < len(tokens):
            partial = min(partial, 16)
        best = max(best, partial)
    return best


def _clues(text: str) -> set[str]:
    found = set()
    if any(_has_word(text, word) for word in _LIFE):
        found.add("life")
    if any(_has_word(text, word) for word in _BANK):
        found.add("bank")
    if any(_has_word(text, word) for word in _FUND):
        found.add("fund")
    return found


def _kind_score(record: dict, clues: set[str]) -> int:
    if len(clues) != 1:
        return 0
    clue = next(iter(clues))
    kind = {"life": "life_insurance", "bank": "bank_deposit", "fund": "mutual_fund"}[clue]
    return 14 if record["kind"] == kind else -12


def _amount_score(record_amount: int, spoken: int | None) -> int:
    if spoken is None or spoken <= 0:
        return 0
    relative = abs(record_amount - spoken) / spoken
    if relative <= 0.10:
        return 25
    if relative <= 0.25:
        return 16
    ratio = max(record_amount, spoken) / min(record_amount, spoken)
    if 8 <= ratio <= 12:
        return -18
    return -6


def _reasons(record: dict, text: str, spoken: int | None, clues: set[str]) -> list[str]:
    reasons = []
    if _name_score(record, text) >= _MIN_NAME:
        reasons.append(f"name {record['person']}")
    if _has_word(text, _norm(record["place"])):
        reasons.append(f"place {record['place']}")
    if spoken is not None and abs(record["amount_inr"] - spoken) / spoken <= 0.10:
        reasons.append("amount")
    if "life" in clues and record["kind"] == "life_insurance":
        reasons.append("agent or policy")
    if "bank" in clues and record["kind"] == "bank_deposit":
        reasons.append("bank")
    if "fund" in clues and record["kind"] == "mutual_fund":
        reasons.append("mutual fund")
    if _has_word(text, "dussehra") and "dussehra" in record["clues"]:
        reasons.append("before Dussehra")
    return reasons


def _score_record(record: dict, text: str, spoken: int | None, clues: set[str]) -> int:
    score = _name_score(record, text)
    if _has_word(text, _norm(record["place"])):
        score += 25
    score += _amount_score(record["amount_inr"], spoken)
    score += _kind_score(record, clues)
    if _has_word(text, "dussehra") and "dussehra" in record["clues"]:
        score += 8
    return score


def _question(first: dict, second: dict) -> str:
    if first["kind"] != second["kind"]:
        return "Two records are close. Was an agent coming to the house, or was this kept at a bank or in a mutual fund?"
    if first["place"] != second["place"]:
        return f"Two records are close. Was this in {first['place']}, or in {second['place']}?"
    return "Two records are close. Say one more thing you remember, and I will look again."


def search_memory(transcript: str, records: list[dict] | None = None) -> dict:
    folded = to_latin(transcript or "")
    text = _norm(folded)
    spoken = parse_amount(folded)
    clues = _clues(text)
    ranked = []
    for record in records or RECORDS:
        score = _score_record(record, text, spoken, clues)
        ranked.append((score, record))
    ranked.sort(key=lambda item: item[0], reverse=True)
    scored = [
        {
            "id": record["id"],
            "person": record["person"],
            "place": record["place"],
            "state": record["state"],
            "kind": record["kind"],
            "amount_inr": record["amount_inr"],
            "year": record["year"],
            "score": score,
            "reasons": _reasons(record, text, spoken, clues),
            "name_score": _name_score(record, text),
        }
        for score, record in ranked
    ]
    best = scored[0]
    runner = scored[1]
    result = {
        "engine": "local",
        "spoken_amount_inr": spoken,
        "top": scored[:3],
    }
    if best["name_score"] < _MIN_NAME or best["score"] < _MIN_SCORE:
        result["status"] = "refuse"
        result["question"] = None
        result["winner_id"] = None
        result["shown"] = []
        return result
    close = (
        runner["name_score"] >= _MIN_NAME
        and runner["score"] >= _MIN_SCORE
        and best["score"] - runner["score"] <= _QUESTION_GAP
        and (best["kind"] != runner["kind"] or best["person"] != runner["person"] or best["place"] != runner["place"])
    )
    if close:
        result["status"] = "question"
        result["question"] = _question(best, runner)
        result["winner_id"] = None
        result["shown"] = _shown(scored, winner=None)
        return result
    result["status"] = "match"
    result["question"] = None
    result["winner_id"] = best["id"]
    result["shown"] = _shown(scored, winner=best)
    return result


def _shown(scored: list[dict], winner: dict | None) -> list[dict]:
    """Up to three cards. A match keeps the winner, the same-name lookalike, and the same-place lookalike."""
    if winner is None:
        return scored[:2]
    cards = [winner]
    other_place = next(
        (row for row in scored if row["id"] != winner["id"] and row["person"] == winner["person"] and row["place"] != winner["place"]),
        None,
    )
    other_person = next(
        (row for row in scored if row["id"] != winner["id"] and row["place"] == winner["place"] and row["person"] != winner["person"]),
        None,
    )
    for row in (other_place, other_person):
        if row is not None:
            cards.append(row)
    if len(cards) < 3:
        for row in scored:
            if row["id"] not in {card["id"] for card in cards} and row["name_score"] >= 16:
                cards.append(row)
            if len(cards) == 3:
                break
    return cards[:3]
