"""Prisma and Timbre. Both stay disconnected until GNANI_API_KEY is set."""

from __future__ import annotations

import os
from pathlib import Path

import httpx

from yaad.answer import VOICES

BASE_URL = "https://api.vachana.ai"
STT_URL = f"{BASE_URL}/stt/v3"
TTS_URL = f"{BASE_URL}/api/v1/tts/inference"


class GnaniNotConfigured(RuntimeError):
    pass


class GnaniError(RuntimeError):
    pass


def api_key() -> str:
    key = os.environ.get("GNANI_API_KEY", "").strip()
    if not key:
        env_path = Path(__file__).resolve().parent.parent / ".env"
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith("GNANI_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if not key:
        raise GnaniNotConfigured("GNANI_API_KEY is not set. Prisma and Timbre are not connected.")
    return key


def configured() -> bool:
    try:
        api_key()
    except GnaniNotConfigured:
        return False
    return True


def transcribe(audio: bytes, filename: str, language_code: str) -> dict:
    """Prisma REST with ITN on, so 'do lakh' can come back as a rupee figure."""
    language = "hi-IN" if language_code == "hi-en" else language_code
    try:
        response = httpx.post(
            STT_URL,
            headers={"X-API-Key-ID": api_key()},
            files={"audio_file": (filename or "memory.wav", audio)},
            data={
                "language_code": language,
                "format": "transcribe",
                "itn_native_numerals": "false",
            },
            timeout=60,
        )
    except GnaniNotConfigured:
        raise
    except httpx.HTTPError as exc:
        raise GnaniError(f"Prisma could not be reached: {exc}") from exc
    if response.status_code != 200:
        raise GnaniError(f"Prisma returned {response.status_code}: {response.text[:300]}")
    body = response.json()
    return {
        "engine": "prisma-v2.5",
        "transcript": body.get("transcript", ""),
        "request_id": body.get("request_id"),
    }


def fix_wav_sizes(wav: bytes) -> bytes:
    """Timbre writes RIFF and data sizes as 0xFFFFFFFF. Players then treat a
    half-minute answer as endless. Write the real sizes before the browser plays it."""
    if len(wav) < 44 or wav[:4] != b"RIFF" or wav[8:12] != b"WAVE":
        return wav
    data = bytearray(wav)
    data[4:8] = (len(data) - 8).to_bytes(4, "little")
    offset = 12
    while offset + 8 <= len(data):
        chunk = data[offset : offset + 4]
        declared = int.from_bytes(data[offset + 4 : offset + 8], "little")
        if chunk == b"data":
            payload = len(data) - (offset + 8)
            data[offset + 4 : offset + 8] = payload.to_bytes(4, "little")
            break
        if declared == 0xFFFFFFFF:
            break
        offset += 8 + declared + (declared % 2)
    return bytes(data)


def synthesize(text: str, language_code: str, speed: float = 0.92, voice: str | None = None) -> bytes:
    """Timbre v2.5, one wav file. The answer is a little slow. A memory can be faster.

    `voice` overrides the answer voice. The caller clips use that so they are
    not Poorvi reading the script again.
    """
    language = language_code if language_code in VOICES else "hi-en"
    try:
        response = httpx.post(
            TTS_URL,
            headers={"X-API-Key-ID": api_key(), "Content-Type": "application/json"},
            json={
                "text": text,
                "voice": voice or VOICES[language],
                "model": "timbre-v2.5",
                "language": language,
                "speed": speed,
                "audio_config": {
                    "sample_rate": 24000,
                    "num_channels": 1,
                    "sample_width": 2,
                    "encoding": "linear_pcm",
                    "container": "wav",
                },
            },
            timeout=60,
        )
    except GnaniNotConfigured:
        raise
    except httpx.HTTPError as exc:
        raise GnaniError(f"Timbre could not be reached: {exc}") from exc
    if response.status_code != 200:
        raise GnaniError(f"Timbre returned {response.status_code}: {response.text[:300]}")
    return fix_wav_sizes(response.content)
