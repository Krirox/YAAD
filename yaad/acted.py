"""Yashvi speaks the twenty memories, as the caller. Prisma hears each one clean, then on a noisy 8 kHz line.

Yashvi is a Timbre voice, conversational, slower than the Poorvi rehearsal.
These files are synthetic. They are not a microphone recording.
"""

from __future__ import annotations

import json
from pathlib import Path

from yaad.amounts import parse_amount
from yaad.clips import CLIPS
from yaad.gnani import GnaniError, synthesize, transcribe
from yaad.phone import to_phone
from yaad.score import evaluate_heard

ROOT = Path(__file__).resolve().parent.parent / "audio" / "acted"
CLEAN = ROOT / "clean"
NOISY = ROOT / "noisy"
CALLER_VOICE = "Yashvi"
CALLER_SPEED = 0.86


def _speak() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    NOISY.mkdir(parents=True, exist_ok=True)
    for index, clip in enumerate(CLIPS):
        name = f"{index:02d}.wav"
        clean_path = CLEAN / name
        if clean_path.stat().st_size < 1000 if clean_path.exists() else True:
            clean_path.write_bytes(
                synthesize(clip["text"], "hi-en", speed=CALLER_SPEED, voice=CALLER_VOICE)
            )
            print(f"spoke {name}", flush=True)
        noisy_path = NOISY / name
        noisy_path.write_bytes(to_phone(clean_path.read_bytes(), seed=index + 1))
        print(f"phone {name} bytes {noisy_path.stat().st_size}", flush=True)


def _hear(folder: Path) -> list[str]:
    cache_path = folder / "transcripts.json"
    cached = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    transcripts = []
    for index, _clip in enumerate(CLIPS):
        key = f"{index:02d}"
        if key in cached:
            transcripts.append(cached[key])
            continue
        try:
            heard = transcribe((folder / f"{key}.wav").read_bytes(), f"{key}.wav", "hi-en")
        except GnaniError as exc:
            print(f"FAIL {folder.name} {key}: {exc}", flush=True)
            transcripts.append("")
            continue
        cached[key] = heard["transcript"]
        cache_path.write_text(json.dumps(cached, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"heard {folder.name} {key}: {heard['transcript']}", flush=True)
        transcripts.append(heard["transcript"])
    return transcripts


def _line(label: str, report: dict) -> str:
    record = report["right_record_first"]
    amount = report["amount_exact"]
    refusal = report["correct_refusal"]
    return (
        f"{label}: right record {record['hit']} / {record['of']}, "
        f"amount {amount['hit']} / {amount['of']}, "
        f"refusal {refusal['hit']} / {refusal['of']}"
    )


def _misses(label: str, report: dict) -> list[str]:
    lines = []
    for index, (clip, row) in enumerate(zip(CLIPS, report["rows"])):
        want = clip.get("amount")
        heard = parse_amount(row["text"]) if "amount" in clip else None
        status_miss = row["expect"] != row["got"]
        amount_miss = "amount" in clip and clip["amount"] is not None and heard != clip["amount"]
        if status_miss or amount_miss:
            lines.append(
                f"MISS {label} {index:02d} expect {row['expect']} got {row['got']} "
                f"amount {heard} want {want}: {row['text']}"
            )
    return lines


def main() -> None:
    _speak()
    clean = evaluate_heard(CLIPS, _hear(CLEAN))
    noisy = evaluate_heard(CLIPS, _hear(NOISY))
    lines = [
        f"Timbre {CALLER_VOICE} speaks the twenty memories at speed {CALLER_SPEED}. Synthetic caller, not a microphone.",
        "Prisma writes Devanagari. Clear spellings of the same names are folded. A destroyed name such as जानपतरा is not.",
        "The Poorvi rehearsal to beat on the noisy line: right record 10 / 12, amount 17 / 19, refusal 5 / 5.",
        "Noisy name misses on that rehearsal: Ganpat Rao heard as जानपतरा, Tularam Verma heard as सुलरम.",
        _line("clean", clean),
        _line("noisy 8 kHz", noisy),
    ]
    lines.extend(_misses("clean", clean))
    lines.extend(_misses("noisy", noisy))
    text = "\n".join(lines) + "\n"
    (ROOT / "SCORES.txt").write_text(text, encoding="utf-8")
    print(text, flush=True)


if __name__ == "__main__":
    main()
