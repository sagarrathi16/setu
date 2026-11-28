"""Convert raw SAPI5 WAV files into 16 kHz Mono 16-bit PCM clips using pure Python 3.14+ stdlib."""

from __future__ import annotations

import array
import math
import random
import shutil
import wave
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
FIXTURES_DIR = ROOT / "backend" / "fixtures"
RAW_DIR = FIXTURES_DIR / "raw"


def _resample_linear(mono_samples: array.array, src_rate: int, dst_rate: int = 16000) -> array.array:
    if src_rate == dst_rate or len(mono_samples) < 2:
        return mono_samples
    ratio = src_rate / float(dst_rate)
    out_len = int(len(mono_samples) / ratio)
    out = array.array("h", [0] * out_len)
    for i in range(out_len):
        pos = i * ratio
        idx = int(pos)
        frac = pos - idx
        s0 = mono_samples[idx]
        s1 = mono_samples[idx + 1] if (idx + 1) < len(mono_samples) else s0
        val = int(round(s0 * (1.0 - frac) + s1 * frac))
        out[i] = max(-32767, min(32767, val))
    return out


def convert_to_16khz_noisy_pcm(src_wav: Path, dst_wav: Path, seed: int = 42) -> None:
    with wave.open(str(src_wav), "rb") as wf:
        nchannels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        frames = wf.readframes(wf.getnframes())

    if sampwidth != 2:
        raise ValueError(f"Expected 16-bit WAV input, got sampwidth={sampwidth}")

    samples = array.array("h")
    samples.frombytes(frames)

    if nchannels > 1:
        mono = array.array("h", [
            int(sum(samples[i + c] for c in range(nchannels)) / nchannels)
            for i in range(0, len(samples), nchannels)
        ])
    else:
        mono = samples

    resampled = _resample_linear(mono, framerate, 16000)

    rng = random.Random(seed)
    pad = array.array("h", [0] * 4000)  # 250ms ambient industrial lead/tail
    combined = pad + resampled + pad
    for i in range(len(combined)):
        hum = int(65 * math.sin(2.0 * math.pi * 50.0 * (i / 16000.0)))
        noise = rng.randint(-85, 85)
        combined[i] = max(-32767, min(32767, combined[i] + hum + noise))

    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst_wav), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(16000)
        out.writeframes(combined.tobytes())


def main() -> None:
    for idx, fname in enumerate(
        ["rfq_ss304_bhiwandi.wav", "rfq_copper_stale_margin.wav", "rfq_flanges_moq_margin.wav"],
        start=101,
    ):
        src = RAW_DIR / fname
        dst = FIXTURES_DIR / fname
        convert_to_16khz_noisy_pcm(src, dst, seed=idx)
    if RAW_DIR.exists():
        shutil.rmtree(RAW_DIR)
    print("Ready: 3 x 16 kHz mono Int16 PCM WAV clips in", FIXTURES_DIR)


if __name__ == "__main__":
    main()
