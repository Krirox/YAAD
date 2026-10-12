"""Turn a Timbre wav into a short phone line: 8 kHz, with noise.

Averaging down to 8 kHz drops everything above 4 kHz. Noise sits about 15 dB
under the speech. This is not a handset recording.
"""

from __future__ import annotations

import array
import io
import math
import random
import wave

from yaad.gnani import fix_wav_sizes

PHONE_RATE = 8000


def _read(wav: bytes) -> tuple[int, array.array]:
    fixed = fix_wav_sizes(wav)
    with wave.open(io.BytesIO(fixed), "rb") as src:
        if src.getnchannels() != 1 or src.getsampwidth() != 2:
            raise ValueError("Yaad expected 16-bit mono wav.")
        rate = src.getframerate()
        samples = array.array("h")
        samples.frombytes(src.readframes(src.getnframes()))
    return rate, samples


def _downsample(samples: array.array, rate: int) -> array.array:
    if rate < PHONE_RATE:
        raise ValueError(f"Sample rate {rate} is already below 8 kHz.")
    step = rate / PHONE_RATE
    reduced = array.array("h")
    start = 0.0
    while start + step <= len(samples):
        left = int(start)
        right = int(start + step)
        block = samples[left:right] or array.array("h", [samples[min(left, len(samples) - 1)]])
        reduced.append(int(sum(block) / len(block)))
        start += step
    return reduced


def _mix(samples: array.array, snr_db: float, seed: int) -> array.array:
    if not samples or snr_db >= 80:
        return samples
    energy = sum(sample * sample for sample in samples) / len(samples)
    rms = math.sqrt(energy)
    sigma = rms / (10 ** (snr_db / 20))
    rng = random.Random(seed)
    mixed = array.array("h")
    for sample in samples:
        value = int(sample + rng.gauss(0, sigma))
        mixed.append(max(-32768, min(32767, value)))
    return mixed


def _write(samples: array.array) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as dst:
        dst.setnchannels(1)
        dst.setsampwidth(2)
        dst.setframerate(PHONE_RATE)
        dst.writeframes(samples.tobytes())
    return buf.getvalue()


def to_phone(wav: bytes, snr_db: float = 15.0, seed: int = 1) -> bytes:
    rate, samples = _read(wav)
    return _write(_mix(_downsample(samples, rate), snr_db, seed))
