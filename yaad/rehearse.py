"""Timbre speaks the twenty memories. Prisma hears each one clean, then on a noisy 8 kHz line.

This is a rehearsal. It is not the acted-clip score. Acted audio is still a separate step.
"""

from __future__ import annotations

import json
from pathlib import Path

from yaad.clips import CLIPS
from yaad.gnani import GnaniError, synthesize, transcribe
from yaad.phone import to_phone
from yaad.score import evaluate_heard

ROOT = Path(__file__).resolve().parent.parent / "audio" / "rehearsal"
CLEAN = ROOT / "clean"
NOISY = ROOT / "noisy"


def _speak() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    NOISY.mkdir(parents=True, exist_ok=True)
    for index, clip in enumerate(CLIPS):
        name = f"{index:02d}.wav"
        clean_path = CLEAN / name
        if clean_path.stat().st_size < 1000 if clean_path.exists() else True:
            clean_path.write_bytes(synthesize(clip["text"], "hi-en", speed=1.0))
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


def main() -> None:
    _speak()
    clean = evaluate_heard(CLIPS, _hear(CLEAN))
    noisy = evaluate_heard(CLIPS, _hear(NOISY))
    lines = [
        "Timbre rehearsal of the twenty scripted memories. Not acted audio.",
        _line("clean", clean),
        _line("noisy 8 kHz", noisy),
    ]
    for label, report in (("clean", clean), ("noisy", noisy)):
        for row in report["rows"]:
            if row["expect"] != row["got"]:
                lines.append(f"MISS {label} {row['expect']} got {row['got']}: {row['text']}")
    text = "\n".join(lines) + "\n"
    (ROOT / "SCORES.txt").write_text(text, encoding="utf-8")
    print(text, flush=True)


if __name__ == "__main__":
    main()
