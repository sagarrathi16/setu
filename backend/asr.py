"""Keyless runtime status telemetry, bundled WAV fixtures, and optional Cloud ASR router."""

from __future__ import annotations

import json
import os
import re
import urllib.parse
from pathlib import Path
from typing import Any

import httpx


FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

# Curated <=50 domain keyterms (<=64 chars each) for Sarvam saaras:v4 biasing
SARVAM_B2B_KEYTERMS: tuple[str, ...] = (
    "SS 304",
    "SS 304L",
    "SS 316L",
    "SS 202",
    "Sch 10",
    "Sch 40",
    "Sch 80",
    "Schedule 40",
    "ERW pipe",
    "Seamless pipe",
    "GI pipe",
    "Mild Steel",
    "Slip-On Flange",
    "Weld-Neck Flange",
    "XLPE Copper Armoured",
    "4 Core",
    "3.5 Core",
    "25 sqmm",
    "sqmm",
    "Corrugated Box",
    "HSN 7306",
    "HSN 8544",
    "Bhiwandi",
    "Chakan",
    "Peenya",
    "Manesar",
    "Taloja",
    "Vapi",
    "Faridabad",
    "Morbi",
    "Coimbatore",
    "Ankleshwar",
    "Sanand",
    "Sriperumbudur",
    "Jeedimetla",
    "Bhosari",
    "dhai",
    "dedh",
    "ton",
    "meter",
    "inch",
    "pieces",
    "nahi",
    "chahiye",
    "bhejo",
    "GST inclusive",
    "GST extra",
    "discount",
)

DEEPGRAM_B2B_KEYTERMS: tuple[str, ...] = (
    "SS 304",
    "SS 316L",
    "Sch 40",
    "Sch 80",
    "XLPE",
    "sqmm",
    "Flange",
    "Bhiwandi",
    "Manesar",
    "Chakan",
    "Peenya",
    "Vapi",
    "Taloja",
    "dhai",
    "nahi",
)

GROQ_WHISPER_PROMPT = (
    "Indian B2B industrial Hinglish RFQ: dhai ton, dedh ton, SS 304, SS 316L, "
    "2 inch, 3 inch, Sch 40, Sch 80, XLPE Copper Armoured 4 Core 25 sqmm cable, "
    "Slip-On Flange, Manesar, Bhiwandi, Chakan, Peenya, Vapi, Taloja, "
    "500 nahi 800 meter, 18% GST inclusive, GST extra, 15% discount de do, bhejo."
)

_DOMAIN_ANCHORS = {
    "ss", "ms", "gi", "pipe", "pipes", "flange", "flanges", "elbow", "tee", "cable",
    "cables", "wire", "carton", "box", "boxes", "corrugated", "ply", "xlpe", "erw",
    "seamless", "sch", "schedule", "inch", "meter", "metre", "mtr", "ton", "tons",
    "tonne", "kg", "pcs", "piece", "pieces", "coil", "coils", "sqmm", "nb", "gst",
    "discount", "rate", "cost", "price", "quote", "update", "304", "304l", "316",
    "316l", "202", "40", "80", "7304", "7306", "7307", "8544", "4819",
    "bhiwandi", "chakan", "peenya", "manesar", "taloja", "vapi", "faridabad", "morbi",
    "coimbatore", "ankleshwar", "sanand", "sriperumbudur", "jeedimetla", "bhosari",
}

_NUMBER_SPAM_WORDS = {
    "double", "triple", "zero", "one", "two", "three", "four", "five", "six",
    "seven", "eight", "nine", "ten", "ek", "do", "teen", "char", "chaar", "paanch",
    "panch", "chhe", "chhah", "saat", "aath", "nau", "das", "bees", "chaalis",
    "chhiyasi", "point", "dhai", "sau", "hazar",
}

BUNDLED_WAV_FIXTURES: list[dict[str, Any]] = [
    {
        "id": "rfq_ss304_bhiwandi",
        "filename": "rfq_ss304_bhiwandi.wav",
        "title": "Clip 1 · SS 304 Pipe Self-Correction + Bhiwandi + 18% Incl.",
        "duration_label": "~7s · 16 kHz Mono PCM",
        "transcript": "SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive",
        "expected_highlight": "Catches 500 -> 800m correction, computes 4,352.0 kg (134 x 6m lengths) & Bhiwandi freight",
    },
    {
        "id": "rfq_copper_stale_margin",
        "filename": "rfq_copper_stale_margin.wav",
        "title": "Clip 2 · XLPE Copper Cable (>7d Stale Cost Vault Lock)",
        "duration_label": "~6s · 16 kHz Mono PCM",
        "transcript": "XLPE Copper Armoured 4 Core 25 sqmm cable 250 meter Peenya delivery, GST extra",
        "expected_highlight": "Triggers AMBER_MARGIN_GUARD HTTP 409 lock (12-day stale copper rate > 7d threshold)",
    },
    {
        "id": "rfq_flanges_moq_margin",
        "filename": "rfq_flanges_moq_margin.wav",
        "title": "Clip 3 · Pipe + Low-MOQ Flange + 15% Margin Breach",
        "duration_label": "~7s · 16 kHz Mono PCM",
        "transcript": "SS 304 pipe 1 inch Sch 40 120 meter + 4 pcs SS 304 2 inch Flange Chakan, 15% discount de do",
        "expected_highlight": "Multi-line extraction hitting BOTH BELOW_MOQ (4 < 10 pcs) & BELOW_FLOOR_MARGIN",
    },
]


def _read_active_key(env_name: str) -> str:
    val = (os.getenv(env_name) or "").strip()
    if not val or val.lower().startswith("your_") or "placeholder" in val.lower():
        return ""
    return val


def get_runtime_asr_status() -> dict[str, Any]:
    """Inspect optional cloud API keys cleanly; never crash or block when absent."""
    sarvam_set = bool(_read_active_key("SARVAM_API_KEY"))
    deepgram_set = bool(_read_active_key("DEEPGRAM_API_KEY"))
    groq_set = bool(_read_active_key("GROQ_API_KEY"))

    any_cloud = sarvam_set or deepgram_set or groq_set
    mode = "cloud_assisted" if any_cloud else "local_deterministic"
    badge = (
        "Cloud ASR Key Detected — Fallback Chain Armed"
        if any_cloud
        else "Cloud ASR/LLM keys not set — Deterministic Local Engine Active"
    )

    return {
        "mode": mode,
        "badge_text": badge,
        "providers": {
            "sarvam": {"configured": sarvam_set, "model": "saaras:v4", "cogs_per_min": "INR 0.45-0.49"},
            "deepgram": {"configured": deepgram_set, "model": "nova-3", "cogs_per_min": "USD 0.0043-0.0058"},
            "groq": {"configured": groq_set, "model": "whisper-large-v3-turbo", "cogs_per_min": "Tier/Quota"},
            "local_deterministic": {"configured": True, "model": "Hinglish FSM + SQLite FTS5", "cogs_per_min": "INR 0.00"},
        },
        "fallback_chain": [
            "Sarvam saaras:v4",
            "Groq whisper-large-v3-turbo",
            "Deepgram nova-3",
            "Local Deterministic Engine",
        ],
        "unit_economics": {
            "rep_monthly_cogs_inr": "₹250–₹400/rep/mo",
            "desk_monthly_cogs_inr": "₹750–₹1,600/desk/mo (3–5 reps)",
            "desk_saas_price_inr": "₹2,500–₹5,000/desk/mo",
            "blended_gross_margin": "~65%–75%",
        },
    }


def rescue_asr_transcript(raw_text: str) -> str:
    """Apply Wispr-style B2B domain vocabulary normalization to raw ASR output."""
    s = (raw_text or "").strip()
    if not s:
        return ""

    devanagari_tokens = (
        ("नहीं", " nahi "),
        ("ढाई", " dhai "),
        ("डेढ़", " dedh "),
        ("सवा", " 1.25 "),
        ("पौने", " 0.75 "),
        ("हजार", " hazar "),
        ("लाख", " lakh "),
        ("टन", " ton "),
        ("मीटर", " meter "),
        ("पाइप", " pipe "),
        ("इंच", " inch "),
        ("फ्लैंज", " flange "),
        ("फ्लेंज", " flange "),
        ("केबल", " cable "),
        ("कॉपर", " copper "),
        ("चाहिए", " chahiye "),
        ("भेजो", " bhejo "),
        ("मनसीरो", " Manesar "),
        ("मानेसर", " Manesar "),
        ("मानसर", " Manesar "),
        ("भिवंडी", " Bhiwandi "),
        ("भिवांडी", " Bhiwandi "),
        ("चाकन", " Chakan "),
        ("पीन्या", " Peenya "),
    )
    for src, dst in devanagari_tokens:
        if src in s:
            s = s.replace(src, dst)

    # Recombine Indian-English split hundreds ("100 and 20" -> "120", "200 and 50" -> "250")
    s = re.sub(
        r"\b([1-9])00\s+and\s+([1-9]\d?)\b",
        lambda m: str(int(m.group(1)) * 100 + int(m.group(2))),
        s,
        flags=re.IGNORECASE,
    )

    rules: tuple[tuple[str, str], ...] = (
        (r"\b(?:tri[\s-]*ton)\b", "dhai ton"),
        (r"\b(?:double\s+s|es\s+es)\s*(304l?|316l?|202)\b", r"SS \1"),
        (r"\bss\s+three\s+(?:hundred\s+(?:and\s+)?)?(?:zero|oh)\s+four\b", "SS 304"),
        (r"\bs\.c\.h\.?\b", "Sch"),
        (r"\b(?:chahi|chihai|chaiye)\b", "chahiye"),
        (r"\b(?:nhe|nhi|nahe|nahee)\b", "nahi"),
        (r"\b(?:square\s*m\.?\s*m\.?|sq\.?\s*mm|square\s+millimeter(?:s)?)\b", "sqmm"),
        (r"\b(?:dbhiwandi|dbivandi|dhivandi|biwandi|bhivandi|bhivndi|beevandi|vivandi|viwandi|bhiwandi)\b", "Bhiwandi"),
        (r"\b(?:choke\s+on|chakun|chakana|chakna|chakkna|chakhana|chakhan|chakkan|chakan)\b", "Chakan"),
        (r"\b(?:peena|pena|pinya|piniya|peeniya|peenya)\b", "Peenya"),
        (r"\b(?:manasiro|mansiro|manisar|maneesar|mansera|manseera|manesar)\b", "Manesar"),
        (r"\b(discount|off|less)\s+to\s+do\b", r"\1 de do"),
    )
    for pat, repl in rules:
        s = re.sub(pat, repl, s, flags=re.IGNORECASE)

    # Rescue pipe/cable length ASR drift ("150 litre" -> "150 meter")
    if re.search(r"\b(?:pipe|pipes|tube|cable|cables|wire|sch|xlpe|sqmm|erw|seamless)\b", s, flags=re.IGNORECASE):
        s = re.sub(r"\b(\d+(?:\.\d+)?)\s*(?:litre|litres|liter|liters|ltr|ltrs)\b", r"\1 meter", s, flags=re.IGNORECASE)

    return re.sub(r"\s+", " ", s).strip()


def looks_like_asr_hallucination(text: str) -> bool:
    """Detect ungrounded digit/number word spam when ASR hears noise or clipped speech."""
    tokens = re.findall(r"[a-z0-9]+", (text or "").lower())
    if not tokens:
        return True
    if any(tok in _DOMAIN_ANCHORS for tok in tokens):
        return False
    num_count = sum(1 for tok in tokens if tok in _NUMBER_SPAM_WORDS or tok.isdigit())
    return num_count >= 5 or (len(tokens) >= 4 and (num_count / len(tokens)) >= 0.5)


async def transcribe_audio_bytes(
    audio_bytes: bytes,
    filename: str = "mic.wav",
    fixture_id: str | None = None,
    preferred_provider: str = "auto",
) -> dict[str, Any]:
    """Use bundled ground-truth specs for 1-click WAV samples, and Sarvam -> Groq -> Deepgram for live mic."""
    if fixture_id:
        for fix in BUNDLED_WAV_FIXTURES:
            if fix["id"] == fixture_id or fix["filename"] == fixture_id:
                return {
                    "ok": True,
                    "provider_used": "bundled_wav_fixture",
                    "transcript": fix["transcript"],
                    "keyless_fallback": get_runtime_asr_status()["mode"] == "local_deterministic",
                    "notice": "Loaded bundled 16 kHz Hinglish WAV clip.",
                    "bytes_received": len(audio_bytes),
                }

    cloud = await _try_cloud_asr_chain(audio_bytes, filename, preferred_provider=preferred_provider)
    if cloud is not None:
        return cloud

    return {
        "ok": False,
        "provider_used": "local_deterministic",
        "keyless_fallback": True,
        "error_code": "key_not_set",
        "notice": (
            "Live mic denied — API key not set. Dictate via Wispr Flow Desktop, "
            "paste raw IndiaMART text, or play any sample clip."
        ),
        "bytes_received": len(audio_bytes),
    }


async def _call_sarvam_stt(client: httpx.AsyncClient, api_key: str, audio_bytes: bytes, filename: str) -> str:
    resp = await client.post(
        "https://api.sarvam.ai/speech-to-text",
        headers={"api-subscription-key": api_key},
        data={
            "model": "saaras:v4",
            "language_code": "unknown",
            "mode": "codemix",
            "keyterms": json.dumps(list(SARVAM_B2B_KEYTERMS)),
        },
        files={"file": (filename, audio_bytes, "audio/wav")},
    )
    if resp.status_code != 200:
        return ""
    return (resp.json().get("transcript") or "").strip()


async def _call_groq_stt(client: httpx.AsyncClient, api_key: str, audio_bytes: bytes, filename: str) -> str:
    resp = await client.post(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        headers={"Authorization": f"Bearer {api_key}"},
        data={
            "model": "whisper-large-v3-turbo",
            "prompt": GROQ_WHISPER_PROMPT,
        },
        files={"file": (filename, audio_bytes, "audio/wav")},
    )
    if resp.status_code != 200:
        return ""
    return (resp.json().get("text") or "").strip()


async def _call_deepgram_stt(client: httpx.AsyncClient, api_key: str, audio_bytes: bytes) -> str:
    kt_qs = "&".join(f"keyterm={urllib.parse.quote(k)}" for k in DEEPGRAM_B2B_KEYTERMS)
    resp = await client.post(
        f"https://api.deepgram.com/v1/listen?model=nova-3&language=multi&smart_format=true&{kt_qs}",
        headers={
            "Authorization": f"Token {api_key}",
            "Content-Type": "audio/wav",
        },
        content=audio_bytes,
    )
    if resp.status_code != 200:
        return ""
    data = resp.json()
    return (
        data.get("results", {})
        .get("channels", [{}])[0]
        .get("alternatives", [{}])[0]
        .get("transcript", "")
        .strip()
    )


async def _try_cloud_asr_chain(
    audio_bytes: bytes,
    filename: str,
    preferred_provider: str = "auto",
) -> dict[str, Any] | None:
    keys = {
        "sarvam": _read_active_key("SARVAM_API_KEY"),
        "groq": _read_active_key("GROQ_API_KEY"),
        "deepgram": _read_active_key("DEEPGRAM_API_KEY"),
    }
    available = [name for name, key in keys.items() if key]
    if not available:
        return None

    provider_labels = {
        "sarvam": "sarvam_saaras_v4",
        "groq": "groq_whisper_large_v3_turbo",
        "deepgram": "deepgram_nova_3",
    }

    pref = preferred_provider.lower().strip()
    if pref in ("sarvam", "groq", "deepgram") and keys[pref]:
        order = [pref] + [p for p in ("sarvam", "groq", "deepgram") if p != pref and keys[p]]
    else:
        order = [p for p in ("sarvam", "groq", "deepgram") if keys[p]]

    first_candidate: tuple[str, str, str] | None = None

    async with httpx.AsyncClient(timeout=15.0) as client:
        for idx, prov in enumerate(order):
            raw_txt = ""
            try:
                if prov == "sarvam":
                    raw_txt = await _call_sarvam_stt(client, keys["sarvam"], audio_bytes, filename)
                elif prov == "groq":
                    raw_txt = await _call_groq_stt(client, keys["groq"], audio_bytes, filename)
                elif prov == "deepgram":
                    raw_txt = await _call_deepgram_stt(client, keys["deepgram"], audio_bytes)
            except Exception:
                continue

            if not raw_txt:
                continue

            cleaned = rescue_asr_transcript(raw_txt)
            is_spam = looks_like_asr_hallucination(cleaned)

            if pref == "auto" and is_spam and idx == 0 and len(order) > 1:
                if first_candidate is None:
                    first_candidate = (prov, cleaned, raw_txt)
                continue

            return {
                "ok": True,
                "provider_used": provider_labels[prov],
                "provider_key": prov,
                "transcript": cleaned,
                "raw_transcript": raw_txt,
                "available_providers": available,
                "rescued_by_fallback": idx > 0 and first_candidate is not None,
                "keyless_fallback": False,
                "bytes_received": len(audio_bytes),
            }

    if first_candidate is not None:
        prov, cleaned, raw_txt = first_candidate
        return {
            "ok": True,
            "provider_used": provider_labels[prov],
            "provider_key": prov,
            "transcript": cleaned,
            "raw_transcript": raw_txt,
            "available_providers": available,
            "rescued_by_fallback": False,
            "keyless_fallback": False,
            "bytes_received": len(audio_bytes),
        }

    return None
