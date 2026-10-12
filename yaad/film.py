"""Cut the 60-second film from the real search and the Hindi Timbre file.

The policy-number form, the sentence, the Rs 20,000 and Sita Ram cards going
grey, Timbre, then the banner and the two hashtags. No music is added.
"""

from __future__ import annotations

import subprocess
import wave
from pathlib import Path

from yaad.amounts import format_inr
from yaad.answer import speakable
from yaad.clips import CLIPS
from yaad.search import search_memory

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "audio" / "hindi-answer.wav"
OUT = ROOT / "film" / "yaad-60.mp4"
NOTES = ROOT / "film" / "CUT.txt"

WIDTH = 1920
HEIGHT = 1080
FPS = 24
DURATION = 60.0

DEEP = (11, 58, 47)
CREAM = (251, 247, 240)
INK = (28, 25, 22)
MUTED = (92, 86, 78)
GOLD = (138, 90, 18)
CARD = (243, 238, 228)
WIN = (231, 243, 236)
WHITE = (255, 255, 255)
GREY_CARD = (214, 210, 202)
GREY_INK = (110, 106, 100)
RED = (140, 40, 32)

SAMPLE = CLIPS[0]["text"]
HASHTAGS = ("#GnaniAI", "#GreatIndianAIInternshipChallenge")


def wav_seconds(path: Path = WAV) -> float:
    with wave.open(str(path), "rb") as src:
        return src.getnframes() / src.getframerate()


def timeline(audio_seconds: float) -> dict:
    """Opening beats, then the whole Hindi file, then ten seconds of banner."""
    banner = 10.0
    opening_floor = 18.0
    if audio_seconds + banner + opening_floor > DURATION:
        banner = max(8.0, DURATION - audio_seconds - opening_floor)
    speech_start = DURATION - banner - audio_seconds
    form = 6.0
    sentence = 7.0
    if form + sentence > speech_start - 4:
        room = speech_start - 4
        form = room * 6 / 13
        sentence = room * 7 / 13
    return {
        "duration": DURATION,
        "form_end": form,
        "sentence_end": form + sentence,
        "speech_start": speech_start,
        "banner_start": speech_start + audio_seconds,
        "banner": banner,
    }


def card_row(shown: list[dict], winner_id: str) -> list[dict]:
    """Alwar's Rs 20,000 on the left, the life policy in the middle, Sita Ram on the right."""
    winner = next(row for row in shown if row["id"] == winner_id)
    foils = [row for row in shown if row["id"] != winner_id]
    foils.sort(key=lambda row: (row["amount_inr"] != 20000, row["person"] != "Sita Ram"))
    if len(foils) != 2:
        raise ValueError("The film needs the two lookalikes beside the life policy.")
    return [foils[0], winner, foils[1]]


def _blend(a: tuple[int, int, int], b: tuple[int, int, int], amount: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * amount) for i in range(3))


def _wrap(draw, text: str, font, width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = word if not current else f"{current} {word}"
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _text(draw, text: str, font, x: int, y: int, fill, width: int, leading: int) -> int:
    for line in _wrap(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def _fonts():
    from PIL import ImageFont

    regular = Path(r"C:\Windows\Fonts\segoeui.ttf")
    bold = Path(r"C:\Windows\Fonts\segoeuib.ttf")
    hindi = Path(r"C:\Windows\Fonts\Nirmala.ttc")
    if not regular.exists() or not bold.exists() or not hindi.exists():
        raise FileNotFoundError("The film needs Segoe UI and Nirmala UI.")

    def face(path: Path, size: int, index: int = 0):
        return ImageFont.truetype(str(path), size, index=index)

    return {
        "s": face(regular, 28),
        "m": face(regular, 36),
        "l": face(bold, 64),
        "xl": face(bold, 84),
        "card": face(bold, 36),
        "small": face(regular, 26),
        "hi": face(hindi, 34),
    }


def _header(draw, fonts, eyebrow: str, title: str) -> None:
    draw.rectangle((0, 0, WIDTH, 168), fill=DEEP)
    draw.text((80, 36), eyebrow, font=fonts["s"], fill=GOLD)
    draw.text((80, 74), title, font=fonts["l"], fill=CREAM)


def _form(draw, fonts, blink: bool) -> None:
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=CREAM)
    draw.rounded_rectangle((460, 160, 1460, 900), radius=18, fill=WHITE, outline=(180, 170, 155), width=2)
    draw.text((520, 210), "The form she is given", font=fonts["s"], fill=GOLD)
    draw.text((520, 260), "Unclaimed insurance", font=fonts["l"], fill=INK)
    draw.text((520, 420), "Policy number", font=fonts["card"], fill=INK)
    draw.text((820, 420), "Required", font=fonts["s"], fill=RED)
    draw.rounded_rectangle((520, 480, 1400, 580), radius=8, fill=WHITE, outline=(120, 110, 100), width=3)
    if blink:
        draw.rectangle((548, 500, 554, 560), fill=INK)
    draw.text((520, 640), "If the policy number is not known, visit the insurer's office.", font=fonts["m"], fill=MUTED)
    draw.text((520, 780), "She does not have the number. The field stays empty.", font=fonts["m"], fill=INK)


def _sentence(draw, fonts, shown: str) -> None:
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=CREAM)
    _header(draw, fonts, "WHAT SHE CAN SAY", "Yaad")
    draw.rounded_rectangle((80, 230, 1840, 860), radius=18, fill=WHITE, outline=(217, 208, 192), width=2)
    _text(draw, shown, fonts["l"], 130, 290, INK, 1660, 86)
    draw.text((130, 760), "A name. A village. An agent used to come. Do lakh.", font=fonts["m"], fill=GOLD)


def _card(draw, fonts, row: dict, box: tuple[int, int, int, int], grey: float, winner: bool) -> None:
    x0, y0, x1, y1 = box
    if winner:
        fill, ink, edge = WIN, INK, (17, 85, 68)
        label = "This one"
    else:
        fill = _blend(CARD, GREY_CARD, grey)
        ink = _blend(INK, GREY_INK, grey)
        edge = _blend((180, 170, 155), (190, 188, 180), grey)
        label = "Not chosen" if grey > 0.85 else "Close"
    draw.rounded_rectangle(box, radius=16, fill=fill, outline=edge, width=4 if winner else 2)
    kind = {"life_insurance": "Life insurance", "bank_deposit": "Bank deposit", "mutual_fund": "Mutual fund"}[row["kind"]]
    draw.text((x0 + 28, y0 + 28), label, font=fonts["s"], fill=GOLD if winner else ink)
    draw.text((x0 + 28, y0 + 80), row["person"], font=fonts["card"], fill=ink)
    draw.text((x0 + 28, y0 + 150), f"{kind}", font=fonts["small"], fill=ink)
    draw.text((x0 + 28, y0 + 190), f"{row['place']}, {row['state']}", font=fonts["small"], fill=ink)
    draw.text((x0 + 28, y0 + 270), f"Rs {format_inr(row['amount_inr'])}", font=fonts["l"], fill=ink)


def _cards(draw, fonts, rows: list[dict], grey: float) -> None:
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=CREAM)
    _header(draw, fonts, "THE PRACTICE INDEX", "One record fits")
    draw.text((80, 200), "Rs 20,000 and Sita Ram go grey. The life policy stays.", font=fonts["m"], fill=MUTED)
    width = 540
    gap = 40
    left = (WIDTH - (width * 3 + gap * 2)) // 2
    for index, row in enumerate(rows):
        x = left + index * (width + gap)
        winner = index == 1
        _card(draw, fonts, row, (x, 300, x + width, 860), 0.0 if winner else grey, winner)


def _timbre(draw, fonts, hindi: str, progress: float) -> None:
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=CREAM)
    _header(draw, fonts, "TIMBRE V2.5  ·  NALINI  ·  HINDI", "What she hears")
    y = _text(draw, hindi, fonts["hi"], 80, 230, INK, 1760, 52)
    draw.text((80, max(y + 24, 760)), "Practice list. Not a payment. Helpline 1 5 5 2 5 5.", font=fonts["m"], fill=GOLD)
    draw.rounded_rectangle((80, 900, 1840, 924), radius=8, fill=(230, 224, 214))
    draw.rounded_rectangle((80, 900, 80 + int(1760 * progress), 924), radius=8, fill=(17, 85, 68))


def _banner(draw, fonts) -> None:
    draw.rectangle((0, 0, WIDTH, HEIGHT), fill=DEEP)
    draw.text((80, 160), "Practice index. Real problem.", font=fonts["xl"], fill=CREAM)
    _text(
        draw,
        "Yaad does not collect money, an OTP, or a transfer.",
        fonts["l"],
        80,
        320,
        CREAM,
        1760,
        84,
    )
    draw.text((80, 620), HASHTAGS[0], font=fonts["xl"], fill=GOLD)
    draw.text((80, 740), HASHTAGS[1], font=fonts["l"], fill=GOLD)
    draw.text((80, 900), "The life policy stayed. Rs 20,000 and Sita Ram did not.", font=fonts["m"], fill=CREAM)


def _grey_at(t: float, marks: dict) -> float:
    span = marks["speech_start"] - marks["sentence_end"]
    local = (t - marks["sentence_end"]) / span
    if local < 0.28:
        return 0.0
    if local > 0.72:
        return 1.0
    return (local - 0.28) / 0.44


def _frame(t: float, marks: dict, fonts, rows: list[dict], hindi: str):
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (WIDTH, HEIGHT), CREAM)
    draw = ImageDraw.Draw(image)
    if t < marks["form_end"]:
        _form(draw, fonts, blink=int(t * 2) % 2 == 0)
    elif t < marks["sentence_end"]:
        span = marks["sentence_end"] - marks["form_end"]
        chars = int(len(SAMPLE) * min(1.0, (t - marks["form_end"]) / (span * 0.72)))
        _sentence(draw, fonts, SAMPLE[: max(chars, 1)])
    elif t < marks["speech_start"]:
        _cards(draw, fonts, rows, _grey_at(t, marks))
    elif t < marks["banner_start"]:
        progress = (t - marks["speech_start"]) / (marks["banner_start"] - marks["speech_start"])
        _timbre(draw, fonts, hindi, min(1.0, progress))
    else:
        _banner(draw, fonts)
    return image


def _notes(marks: dict, audio_seconds: float) -> str:
    return "\n".join(
        [
            "Yaad. 1920x1080, 24 fps, 60 seconds. No music.",
            f"Audio is audio/hindi-answer.wav ({audio_seconds:.2f}s), Timbre Hindi, starting at {marks['speech_start']:.2f}s.",
            f"{0:.2f}–{marks['form_end']:.2f}  The policy-number form. The field stays empty.",
            f"{marks['form_end']:.2f}–{marks['sentence_end']:.2f}  The sentence she can say.",
            f"{marks['sentence_end']:.2f}–{marks['speech_start']:.2f}  Three cards. Rs 20,000 and Sita Ram go grey. The Khairthal life policy stays.",
            f"{marks['speech_start']:.2f}–{marks['banner_start']:.2f}  Timbre speaks the Hindi answer, including the practice-list line.",
            f"{marks['banner_start']:.2f}–{DURATION:.2f}  The banner, then {HASHTAGS[0]} and {HASHTAGS[1]}.",
            "",
        ]
    )


def render() -> Path:
    import imageio_ffmpeg

    audio_seconds = wav_seconds()
    marks = timeline(audio_seconds)
    found = search_memory(SAMPLE)
    rows = card_row(found["shown"], found["winner_id"])
    hindi = speakable(found, "hi-IN")
    fonts = _fonts()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    delay = str(int(round(marks["speech_start"] * 1000)))
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
        "-i",
        str(WAV),
        "-filter_complex",
        f"[1:a]adelay={delay}|{delay},apad=whole_dur={int(DURATION)}[a]",
        "-map",
        "0:v",
        "-map",
        "[a]",
        "-t",
        str(int(DURATION)),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(FPS),
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-movflags",
        "+faststart",
        str(OUT),
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    frames = int(DURATION * FPS)
    try:
        for index in range(frames):
            frame = _frame(index / FPS, marks, fonts, rows, hindi)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
    error = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    code = proc.wait()
    if code != 0:
        raise RuntimeError(error.strip() or f"ffmpeg exited {code}")
    NOTES.write_text(_notes(marks, audio_seconds), encoding="utf-8")
    return OUT


def main() -> None:
    path = render()
    print(NOTES.read_text(encoding="utf-8"), flush=True)
    print(path, flush=True)


if __name__ == "__main__":
    main()
