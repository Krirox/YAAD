"""Three numbers the write-up can defend, on the twenty scripted memories."""

from __future__ import annotations

from yaad.amounts import parse_amount
from yaad.clips import CLIPS
from yaad.records import RECORDS
from yaad.search import search_memory


def _expected_id(clip: dict) -> str | None:
    if clip["status"] != "match":
        return None
    for record in RECORDS:
        if (
            record["person"] == clip["person"]
            and record["place"] == clip["place"]
            and record["kind"] == clip["kind"]
        ):
            return record["id"]
    raise KeyError(clip["text"])


def evaluate_heard(clips: list[dict], transcripts: list[str]) -> dict:
    """Same three numbers as evaluate(), using what Prisma wrote down."""
    if len(clips) != len(transcripts):
        raise ValueError("Each memory needs one transcript.")
    heard = []
    for clip, transcript in zip(clips, transcripts):
        row = dict(clip)
        row["text"] = transcript
        heard.append(row)
    return evaluate(heard)


def evaluate(clips: list[dict] | None = None) -> dict:
    clips = clips or CLIPS
    match_hits = match_total = 0
    amount_hits = amount_total = 0
    refuse_hits = refuse_total = 0
    question_hits = question_total = 0
    rows = []
    for clip in clips:
        found = search_memory(clip["text"])
        if clip["status"] == "match":
            match_total += 1
            ok = found["winner_id"] == _expected_id(clip)
            match_hits += int(ok)
        if clip["status"] == "question":
            question_total += 1
            ok = found["status"] == "question" and found["winner_id"] is None
            question_hits += int(ok)
        if clip["status"] == "refuse":
            refuse_total += 1
            ok = found["status"] == "refuse"
            refuse_hits += int(ok)
        if "amount" in clip and clip["amount"] is not None:
            amount_total += 1
            heard = parse_amount(clip["text"])
            amount_hits += int(heard == clip["amount"])
        rows.append({"text": clip["text"], "expect": clip["status"], "got": found["status"], "winner_id": found["winner_id"]})
    return {
        "clips": len(clips),
        "right_record_first": {"hit": match_hits, "of": match_total},
        "amount_exact": {"hit": amount_hits, "of": amount_total},
        "one_question": {"hit": question_hits, "of": question_total},
        "correct_refusal": {"hit": refuse_hits, "of": refuse_total},
        "rows": rows,
    }


def main() -> None:
    report = evaluate()
    record = report["right_record_first"]
    amount = report["amount_exact"]
    question = report["one_question"]
    refusal = report["correct_refusal"]
    print(f"scripted memories: {report['clips']}")
    print(f"right record first: {record['hit']} / {record['of']}")
    print(f"amount exact: {amount['hit']} / {amount['of']}")
    print(f"one question kept: {question['hit']} / {question['of']}")
    print(f"correct refusal: {refusal['hit']} / {refusal['of']}")
    for row in report["rows"]:
        if row["expect"] != row["got"]:
            print(f"MISS {row['expect']} got {row['got']}: {row['text']}")


if __name__ == "__main__":
    main()
