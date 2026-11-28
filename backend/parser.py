"""Deterministic Hinglish B2B RFQ Spec Parser & Cost Update Command Extractor."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from backend.db import get_all_hubs, get_all_skus


CORRECTION_MARKERS = r"(?:nahi|nahin|nhi|nhe|nahe|nahee|not|no|cancel|sorry|actually|instead of|replace with|make it|change to)"

HINDI_NUM_WORDS: dict[str, float] = {
    "ek": 1.0,
    "do": 2.0,
    "teen": 3.0,
    "char": 4.0,
    "chaar": 4.0,
    "paanch": 5.0,
    "panch": 5.0,
    "chhe": 6.0,
    "saat": 7.0,
    "aath": 8.0,
    "das": 10.0,
    "bees": 20.0,
    "pachees": 25.0,
    "pachas": 50.0,
    "sau": 100.0,
    "dedh": 1.5,
    "dhai": 2.5,
}

UNIT_ALIASES: dict[str, str] = {
    "meter": "meter",
    "meters": "meter",
    "metre": "meter",
    "metres": "meter",
    "mtr": "meter",
    "mtrs": "meter",
    "rmt": "meter",
    "m": "meter",
    "kg": "kg",
    "kgs": "kg",
    "kilo": "kg",
    "kilos": "kg",
    "ton": "ton",
    "tons": "ton",
    "tonne": "ton",
    "mt": "ton",
    "pc": "pcs",
    "pcs": "pcs",
    "nos": "pcs",
    "piece": "pcs",
    "pieces": "pcs",
    "box": "pcs",
    "boxes": "pcs",
    "carton": "pcs",
    "cartons": "pcs",
    "length": "length",
    "lengths": "length",
    "coil": "coil",
    "coils": "coil",
    "roll": "coil",
}

PRODUCT_KEYWORDS = (
    "pipe", "pipes", "flange", "flanges", "elbow", "elbows", "tee", "tees",
    "cable", "cables", "wire", "carton", "cartons", "box", "boxes", "corrugated",
    "ply", "ss", "ms", "gi", "xlpe", "seamless", "erw", "304", "304l", "316", "316l",
)

NB_TO_INCH: dict[str, str] = {
    "15": "0.5 inch",
    "20": "0.5 inch",
    "25": "1 inch",
    "40": "1.5 inch",
    "50": "2 inch",
    "80": "3 inch",
    "100": "4 inch",
}

MM_DIM_TO_INCH: dict[str, str] = {
    "21": "0.5 inch",
    "21.3": "0.5 inch",
    "25": "1 inch",
    "33": "1 inch",
    "33.4": "1 inch",
    "40": "1.5 inch",
    "48": "1.5 inch",
    "48.3": "1.5 inch",
    "50": "2 inch",
    "60": "2 inch",
    "60.3": "2 inch",
    "80": "3 inch",
    "88.9": "3 inch",
    "100": "4 inch",
    "114.3": "4 inch",
}


@dataclass
class ParsedLineClause:
    raw_clause: str
    normalized_clause: str
    sku: dict[str, Any]
    requested_qty: float
    requested_unit: str
    discount_pct: float = 0.0
    target_unit_price_inr: float | None = None
    matched_confidence: float = 0.9


@dataclass
class ParsedRFQ:
    raw_text: str
    buyer_city: str
    transit_days: str
    gst_mode: str  # "extra" | "inclusive"
    global_discount_pct: float
    clauses: list[ParsedLineClause] = field(default_factory=list)


DEVANAGARI_AND_ASR_MAP: tuple[tuple[str, str], ...] = (
    ("नहीं", " nahi "),
    ("ढाई", " 2.5 "),
    ("डेढ़", " 1.5 "),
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

ENGLISH_NUM_WORDS: dict[str, int] = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "twelve": 12,
    "fifteen": 15,
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
}


def _normalize_indian_numbers(text: str) -> str:
    """Expand '500 hazar', '1.2L', '50k', Hindi digits & Devanagari ASR outputs cleanly."""
    s = text

    for src, dst in DEVANAGARI_AND_ASR_MAP:
        if src in s:
            s = s.replace(src, dst)

    # Rescue common English ASR collision for Hinglish 'dhai ton' ("Triton" / "tri-ton"), S.C.H., and hub typos
    s = re.sub(r"\b(?:tri[\s-]*ton)\b", "2.5 ton", s, flags=re.IGNORECASE)
    s = re.sub(r"\bs\.c\.h\.?\b", "Sch", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(?:dbhiwandi|dbivandi|dhivandi|biwandi|bhivandi|bhivndi|beevandi|vivandi|viwandi)\b", "Bhiwandi", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(?:chakana|chakna|chakkna|chakhana|chakhan|chakun|choke\s+on)\b", "Chakan", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(?:mansera|manseera|manasiro|mansiro)\b", "Manesar", s, flags=re.IGNORECASE)
    if re.search(r"\b(?:pipe|pipes|tube|cable|cables|wire|sch|xlpe|sqmm|erw|seamless)\b", s, flags=re.IGNORECASE):
        s = re.sub(r"\b(\d+(?:\.\d+)?)\s*(?:litre|litres|liter|liters|ltr|ltrs)\b", r"\1 meter", s, flags=re.IGNORECASE)

    # Recombine split hundreds from ASR ("100 and 20 meter" -> "120 meter", avoiding clause splits on "and")
    s = re.sub(
        r"\b([1-9])00\s+and\s+([1-9]\d?)\b",
        lambda m: str(int(m.group(1)) * 100 + int(m.group(2))),
        s,
        flags=re.IGNORECASE,
    )

    # Convert spoken English number words directly preceding units/dimensions ("four pieces", "two inch")
    eng_num_pat = "|".join(ENGLISH_NUM_WORDS.keys())
    s = re.sub(
        rf"\b({eng_num_pat})\s+(inch|inches|in|nb|meter|meters|metre|metres|mtr|ton|tons|kg|kgs|pc|pcs|piece|pieces|coil|coils|core|ply)\b",
        lambda m: f"{ENGLISH_NUM_WORDS[m.group(1).lower()]} {m.group(2)}",
        s,
        flags=re.IGNORECASE,
    )

    # Expand standalone 'do/teen/dedh hazar' etc.
    def _word_mult(m: re.Match[str]) -> str:
        word = m.group(1).lower()
        mult_word = m.group(2).lower()
        val = HINDI_NUM_WORDS.get(word, 1.0)
        mult = 100000.0 if mult_word in ("lakh", "lac") else (1000.0 if "hazar" in mult_word or mult_word == "k" else 100.0)
        res = val * mult
        return str(int(res) if res.is_integer() else res)

    word_keys = "|".join(re.escape(k) for k in HINDI_NUM_WORDS)
    s = re.sub(
        rf"\b({word_keys})\s+(hazar|hazaar|lakh|lac|sau)\b",
        _word_mult,
        s,
        flags=re.IGNORECASE,
    )

    # Expand numeric multipliers: 1.5 hazar / 2 lakh / 50k / 1.2L (skip dimensions like 'L' after 304L/316L)
    def _num_mult(m: re.Match[str]) -> str:
        num = float(m.group(1))
        suffix = m.group(2).lower()
        if suffix in ("k", "hazar", "hazaar"):
            res = num * 1000.0
        elif suffix in ("lakh", "lac", "l"):
            res = num * 100000.0
        else:
            res = num
        return str(int(res) if res.is_integer() else res)

    s = re.sub(
        r"\b(\d+(?:\.\d+)?)\s*(hazar|hazaar|lakh|lac)\b",
        _num_mult,
        s,
        flags=re.IGNORECASE,
    )
    # 50k (note: exclude '2k26' etc.)
    s = re.sub(
        r"\b(\d+(?:\.\d+)?)k\b",
        lambda m: str(int(float(m.group(1)) * 1000) if (float(m.group(1)) * 1000).is_integer() else float(m.group(1)) * 1000),
        s,
        flags=re.IGNORECASE,
    )
    # 1.2L -> only when numeric prefix is NOT an industrial grade (304L / 316L / 202L)
    def _lakh_repl(m: re.Match[str]) -> str:
        raw_num = m.group(1)
        if raw_num in ("202", "304", "316"):
            return m.group(0)
        res = float(raw_num) * 100000.0
        return str(int(res) if res.is_integer() else res)

    s = re.sub(r"\b(\d+(?:\.\d+)?)\s*L\b", _lakh_repl, s)

    # Standalone Hindi quantities preceding a unit word (e.g., "das pcs", "paanch coil", "dedh ton")
    unit_pat = "|".join(re.escape(u) for u in UNIT_ALIASES)
    s = re.sub(
        rf"\b({word_keys})\s+({unit_pat})\b",
        lambda m: f"{int(HINDI_NUM_WORDS[m.group(1).lower()]) if HINDI_NUM_WORDS[m.group(1).lower()].is_integer() else HINDI_NUM_WORDS[m.group(1).lower()]} {m.group(2)}",
        s,
        flags=re.IGNORECASE,
    )
    return s


def _reduce_self_corrections(text: str, hub_aliases: list[tuple[str, str]]) -> str:
    """Resolve 'X nahi Y' across quantities, schedules, grades, tax mode, discount, and hubs."""
    s = text

    # 1. Quantity self-corrections: "500 meter nahi 800 meter", "500, nahi 800 meter", "200 kg cancel 1.5 ton"
    unit_pat = "|".join(re.escape(u) for u in UNIT_ALIASES)
    s = re.sub(
        rf"\b(\d+(?:\.\d+)?)\s*({unit_pat})?[,\s]+{CORRECTION_MARKERS}[,\s]+(\d+(?:\.\d+)?)\s*({unit_pat})?\b",
        lambda m: f"{m.group(3)} {m.group(4) or m.group(2) or ''}".strip(),
        s,
        flags=re.IGNORECASE,
    )

    # 2. Schedule self-corrections: "Sch 40 nahi Sch 80", "schedule 10 cancel 40"
    s = re.sub(
        rf"\b(?:sch(?:edule)?\s*-?\s*(?:10|40|80))[,\s]+{CORRECTION_MARKERS}[,\s]+(?:sch(?:edule)?\s*-?\s*)?(10|40|80)\b",
        lambda m: f"Sch {m.group(1)}",
        s,
        flags=re.IGNORECASE,
    )

    # 3. Grade self-corrections: "316 nahi 304", "SS 304 cancel SS 316L", "copper nahi aluminium"
    s = re.sub(
        rf"\b(?:ss\s*)?(?:202|304l?|316l?|ms|gi|copper|cu|aluminium|alu)[,\s]+{CORRECTION_MARKERS}[,\s]+((?:ss\s*)?(?:202|304l?|316l?|ms|gi|copper|cu|aluminium|alu))\b",
        lambda m: m.group(1),
        s,
        flags=re.IGNORECASE,
    )

    # 4. Size / dimension self-corrections: "1 inch nahi 2 inch", "50nb nahi 80nb"
    s = re.sub(
        rf"\b(?:\d+(?:\.\d+)?\s*(?:inch|in|\"|nb|sqmm|ply))[,\s]+{CORRECTION_MARKERS}[,\s]+(\d+(?:\.\d+)?\s*(?:inch|in|\"|nb|sqmm|ply))",
        lambda m: m.group(1),
        s,
        flags=re.IGNORECASE,
    )

    # 5. GST mode self-corrections: "extra nahi inclusive" or "inclusive cancel extra"
    s = re.sub(
        rf"\b(?:gst\s*)?(?:extra|excl(?:usive)?)[,\s]+{CORRECTION_MARKERS}[,\s]+(?:gst\s*)?(inclusive|incl)\b",
        "GST inclusive",
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        rf"\b(?:gst\s*)?(?:inclusive|incl)[,\s]+{CORRECTION_MARKERS}[,\s]+(?:gst\s*)?(extra|exclusive)\b",
        "GST extra",
        s,
        flags=re.IGNORECASE,
    )

    # 6. Discount self-corrections: "5% nahi 12% discount"
    s = re.sub(
        rf"\b\d+(?:\.\d+)?\s*%[,\s]*{CORRECTION_MARKERS}[,\s]+(\d+(?:\.\d+)?\s*%)\b",
        lambda m: m.group(1),
        s,
        flags=re.IGNORECASE,
    )

    # 7. City/hub self-corrections: "Peenya nahi Bhiwandi", "peenya nahi, Chakan"
    all_alias_words = sorted({al for al, _ in hub_aliases if len(al) >= 3}, key=len, reverse=True)
    alias_pat = "|".join(re.escape(a) for a in all_alias_words)
    if alias_pat:
        s = re.sub(
            rf"\b(?:{alias_pat})[,\s]+{CORRECTION_MARKERS}[,\s]+({alias_pat})\b",
            lambda m: m.group(1),
            s,
            flags=re.IGNORECASE,
        )

    return s


def _extract_hub(text: str, hubs: list[dict[str, Any]]) -> tuple[str, str]:
    low = f" {text.lower()} "
    # Check longest alias matches first
    candidates: list[tuple[int, str, str, int]] = []
    for h in hubs:
        terms = [h["hub_name"].lower()] + h["aliases"].lower().split()
        for t in terms:
            if not t:
                continue
            for m in re.finditer(rf"\b{re.escape(t)}\b", low):
                candidates.append((m.end(), h["hub_name"], h["transit_days"], len(t)))
    if candidates:
        # Final mentioned city after self-correction wins!
        candidates.sort(key=lambda x: (x[0], x[3]), reverse=True)
        _, name, transit, _ = candidates[0]
        return name, transit
    # Default freight hub if none stated
    for h in hubs:
        if h["hub_name"] == "Ex-Works":
            return h["hub_name"], h["transit_days"]
    return "Ex-Works", "Same Day Pickup"


def _extract_gst_mode(text: str) -> str:
    low = text.lower()
    # Look for last explicit indicator so trailing clauses win
    last_incl = max([m.start() for m in re.finditer(r"\b(inclusive|incl)\b", low)] or [-1])
    last_extra = max([m.start() for m in re.finditer(r"\b(extra|exclusive|excl)\b", low)] or [-1])
    if last_incl > last_extra:
        return "inclusive"
    return "extra"


def _extract_discount_and_target_price(text: str) -> tuple[float, float | None]:
    discount_pct = 0.0
    target_price: float | None = None

    # e.g. "15% discount", "10 percent chhodo", "5% off"
    disc_matches = list(re.finditer(r"\b(\d+(?:\.\d+)?)\s*(?:%|percent|pct)\s*(?:discount|off|less|chhodo|kam)?\b", text, flags=re.IGNORECASE))
    for m in disc_matches:
        val = float(m.group(1))
        # Ignore GST percentages like "18% GST" or "5% GST"
        tail = text[m.end():m.end() + 18].lower()
        head = text[max(0, m.start() - 12):m.start()].lower()
        if "gst" in tail or "gst" in head or "tax" in tail:
            continue
        if 0.0 < val <= 60.0:
            discount_pct = val

    # e.g. "@ 245", "rate 235", "240 rupay rate"
    rate_m = re.search(r"(?:@|rate|rs\.?|inr|rupay)\s*(\d+(?:\.\d+)?)\b", text, flags=re.IGNORECASE)
    if not rate_m:
        rate_m = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:rupay|rs|inr)\s*(?:rate|per|/)\b", text, flags=re.IGNORECASE)
    if rate_m:
        target_price = float(rate_m.group(1))

    return discount_pct, target_price


def _has_explicit_qty_with_unit(clause: str) -> bool:
    unit_pat = "|".join(re.escape(u) for u in sorted(UNIT_ALIASES, key=len, reverse=True))
    for m in re.finditer(rf"\b(\d+(?:\.\d+)?)\s*({unit_pat})\b", clause, flags=re.IGNORECASE):
        u_raw = m.group(2).lower()
        before = clause[max(0, m.start() - 10):m.start()].lower()
        if u_raw == "m" and ("sch" in before or "ss" in before or "sq" in before):
            continue
        return True
    return False


def _split_line_clauses(text: str) -> list[str]:
    """Split multi-item RFQs carefully without tearing single-item attributes apart."""
    # First split hard line/semicolon/+ delimiters
    raw_parts = re.split(r"(?:\r?\n|;|\+|\band\b|\baur\b)", text, flags=re.IGNORECASE)
    parts: list[str] = []
    for p in raw_parts:
        # Split on comma ONLY when BOTH sides represent complete distinct items with product + explicit qty unit
        sub_bits = [b.strip() for b in p.split(",") if b.strip()]
        if not sub_bits:
            continue
        buf = sub_bits[0]
        for nxt in sub_bits[1:]:
            nxt_l = nxt.lower()
            has_prod = any(re.search(rf"\b{re.escape(kw)}\b", nxt_l) for kw in PRODUCT_KEYWORDS)
            has_qty = _has_explicit_qty_with_unit(nxt_l)
            buf_has_qty = _has_explicit_qty_with_unit(buf)
            if has_prod and has_qty and buf_has_qty and len(buf) > 4:
                parts.append(buf.strip())
                buf = nxt
            else:
                buf = f"{buf}, {nxt}"
        if buf.strip():
            parts.append(buf.strip())

    # Filter parts that look like pure metadata ("Bhiwandi delivery", "18% GST inclusive", "kal tak rate bhejo")
    item_clauses: list[str] = []
    for part in parts:
        pl = part.lower()
        if any(kw in pl for kw in PRODUCT_KEYWORDS):
            item_clauses.append(part)
    if not item_clauses and text.strip():
        return [text.strip()]
    return item_clauses


def _extract_size_hint(clause: str) -> str | None:
    low = clause.lower()
    # Check sqmm / square mm / square millimeter first (cables)
    sq = re.search(r"\b(\d+)\s*(?:sq\s*mm|square\s*mm|square\s*millimeter(?:s)?)\b", low)
    if sq:
        return f"{sq.group(1)} sqmm"
    # Carton dimensions (18x12x12)
    dim = re.search(r"\b(\d+\s*x\s*\d+\s*x\s*\d+)\b", low)
    if dim:
        return dim.group(1).replace(" ", "")
    # Inch forms: 0.5", 1.5 inch, 2 in, 2", 3-inch
    inch = re.search(r'(\b0\.5|\b1\.5|\b[1234])\s*[-–]?\s*(?:\"|inch|inches|in\b)', low)
    if inch:
        return f"{inch.group(1)} inch"
    # Fractional text: half inch, 1/2 inch, 1 1/2 inch
    if re.search(r"\b(half|1/2)\s*(?:inch|in\b)", low):
        return "0.5 inch"
    if re.search(r"\b(1\s*1/2|one\s+and\s+half|dedh)\s*(?:inch|in\b)", low):
        return "1.5 inch"
    # NB form: 50 nb, 25nb
    nb = re.search(r"\b(15|20|25|40|50|80|100)\s*nb\b", low)
    if nb and nb.group(1) in NB_TO_INCH:
        return NB_TO_INCH[nb.group(1)]
    # mm pipe alias: 50mm, 60.3mm
    mm = re.search(r"\b(21\.3|33\.4|48\.3|50|60\.3|80|100)\s*mm\b", low)
    if mm and mm.group(1) in MM_DIM_TO_INCH:
        return MM_DIM_TO_INCH[mm.group(1)]
    return None


def _extract_qty_and_unit(clause: str, sku: dict[str, Any]) -> tuple[float, str]:
    unit_pat = "|".join(re.escape(u) for u in sorted(UNIT_ALIASES, key=len, reverse=True))
    # Prefer explicit number + unit pairs that are NOT dimension/grade/schedule/ply numbers
    matches = list(re.finditer(rf"\b(\d+(?:\.\d+)?)\s*({unit_pat})\b", clause, flags=re.IGNORECASE))
    valid_matches: list[tuple[float, str]] = []
    for m in matches:
        num = float(m.group(1))
        u_raw = m.group(2).lower()
        unit = UNIT_ALIASES[u_raw]
        # Only ignore 'm' immediately attached to schedule/alloy digits (e.g. "Sch 40m", "SS 304m")
        imm_before = clause[max(0, m.start() - 6):m.start()].lower()
        if u_raw == "m" and m.group(1) in {"10", "40", "80", "202", "304", "316"} and (
            "sch" in imm_before or "ss" in imm_before
        ):
            continue
        valid_matches.append((num, unit))

    if valid_matches:
        return valid_matches[-1]

    # Secondary pass: strip dimension/schedule/spec numbers before scanning bare counts
    stripped = re.sub(
        r'\b\d+(?:\.\d+)?\s*[-–]?\s*(?:"|inch|inches|in\b|nb|sqmm|mm|core|ply|%|percent)\b',
        " ",
        clause,
        flags=re.IGNORECASE,
    )
    stripped = re.sub(r"\b(?:sch(?:edule)?|asa|ss|hsn)\s*[-–]?\s*\d+[a-z]*\b", " ", stripped, flags=re.IGNORECASE)
    stripped = re.sub(r"\b\d+\s*x\s*\d+\s*x\s*\d+\b", " ", stripped, flags=re.IGNORECASE)
    spec_tokens = {"304", "316", "202", "10", "40", "80", "15", "25", "50", "100", "1239", "312", "7304", "7306", "7307", "8544", "4819", "18", "5", "150", "300"}
    nums = [float(x) for x in re.findall(r"\b(\d+(?:\.\d+)?)\b", stripped) if x not in spec_tokens]
    if nums:
        return nums[-1], sku["unit_base"]
    return float(sku["moq"]), sku["unit_base"]


_WORD_RE = re.compile(r"\b\w+\b")
_TOKEN_RE = re.compile(r"[a-z0-9.]+")
_SCH_RE = re.compile(r"\b(?:sch(?:edule)?\s*-?\s*)(10|40|80)\b")
_HSN_RE = re.compile(r"\b(7304|7306|7307|8544|4819)\b")


def _prepare_clause_signals(clause: str, size_hint: str | None) -> dict[str, Any]:
    low = clause.lower()
    words = set(_WORD_RE.findall(low))
    sch_m = _SCH_RE.search(low)
    hsn_m = _HSN_RE.search(low)
    return {
        "low": low,
        "words": words,
        "tokens": {t for t in _TOKEN_RE.findall(low) if len(t) >= 2},
        "size_l": size_hint.lower() if size_hint else None,
        "sch_str": f"sch {sch_m.group(1)}" if sch_m else None,
        "hsn_code": hsn_m.group(1) if hsn_m else None,
        "is_flange": any(w in low for w in ("flange", "elbow", "tee", "fitting", "sorf", "wnrf", "blind")),
        "is_cable": any(w in low for w in ("cable", "wire", "xlpe", "armoured", "armored", "sqmm", "square mm", "core", "polycab")),
        "is_pack": any(w in low for w in ("carton", "box", "corrugated", "ply", "packing", "4819")),
        "is_pipe": "pipe" in low or "tube" in low or "sch" in low,
        "fitting_subs": [sub.replace("-", " ") for sub in ("weld-neck", "weld neck", "wnrf", "blind", "slip-on", "slip on", "elbow", "tee", "socket") if sub in low],
        "cable_cores": [core for core in ("3.5 core", "4 core", "2 core") if core in low],
        "pack_plies": [ply.replace(" ", "-") for ply in ("3-ply", "5-ply", "7-ply", "3 ply", "5 ply", "7 ply") if ply in low],
    }


def _score_sku_match(
    clause: str,
    size_hint: str | None,
    sku: dict[str, Any],
    signals: dict[str, Any] | None = None,
) -> float:
    sig = signals if signals is not None else _prepare_clause_signals(clause, size_hint)
    low = sig["low"]
    words = sig["words"]
    grade_l = sku["grade_or_spec"].lower()
    size_l = sku["size_label"].lower()
    cat_l = sku["category"].lower()
    blob = f"{sku['name'].lower()} {grade_l} {size_l} {sku['hsn_code']} {sku['search_aliases'].lower()}"

    score = 0.0

    is_flange = sig["is_flange"]
    is_cable = sig["is_cable"]
    is_pack = sig["is_pack"]
    is_pipe = sig["is_pipe"]

    if is_flange:
        score += 40.0 if cat_l == "fitting" else -25.0
    elif is_cable:
        score += 40.0 if cat_l == "cable" else -25.0
    elif is_pack:
        score += 40.0 if cat_l == "packaging" else -25.0
    elif is_pipe:
        score += 35.0 if cat_l == "pipe" else -15.0

    # Specific alloy/material exact check
    if "316l" in low:
        score += 35.0 if grade_l.startswith("ss 316l") else -10.0
    elif "316" in low:
        score += 35.0 if (grade_l.startswith("ss 316") and "316l" not in grade_l) else (15.0 if "316" in grade_l else -20.0)
    elif "304l" in low:
        score += 35.0 if grade_l.startswith("ss 304l") else -10.0
    elif "304" in low:
        score += 35.0 if (grade_l.startswith("ss 304") and "304l" not in grade_l) else (-20.0 if "316" in grade_l else 0.0)
    elif "ms" in words or "mild steel" in low or "1239" in low:
        score += 32.0 if "1239" in grade_l else -10.0
    elif "gi" in words or "galvanized" in low:
        score += 35.0 if "gi" in grade_l else -10.0

    # Seamless vs ERW preference
    if "seamless" in low or "smls" in low or "7304" in low:
        score += 18.0 if "seamless" in blob else -8.0
    elif "erw" in low or "welded" in low or "7306" in low:
        score += 18.0 if "erw" in blob else 0.0
    elif cat_l == "pipe" and "erw" in blob:
        score += 6.0  # Default economical ERW when unspecified

    # Schedule / Core / Ply matching
    sch_str = sig["sch_str"]
    if sch_str:
        score += 28.0 if sch_str in size_l else -15.0
    elif cat_l == "pipe" and "sch 40" in size_l:
        score += 5.0

    # Size match
    if sig["size_l"]:
        score += 30.0 if sig["size_l"] in size_l else -12.0

    # Fitting subtype
    if sig["fitting_subs"]:
        name_norm = sku["name"].lower().replace("-", " ")
        for sub_norm in sig["fitting_subs"]:
            if sub_norm in name_norm:
                score += 24.0

    # Cable core count & conductor
    if is_cable:
        if "copper" in low or "cu" in words or "polycab" in low:
            score += 20.0 if "cu" in grade_l or "copper" in blob else -20.0
        elif "alum" in low or "al" in words:
            score += 20.0 if "al" in grade_l or "aluminium" in blob else -20.0
        for core in sig["cable_cores"]:
            if core in size_l:
                score += 22.0

    # Carton ply matching
    if is_pack:
        for ply_norm in sig["pack_plies"]:
            if ply_norm in grade_l:
                score += 24.0

    # HSN explicit bonus
    if sig["hsn_code"] and sku["hsn_code"] == sig["hsn_code"]:
        score += 25.0

    # Lexical token overlap fallback
    blob_tokens = set(_TOKEN_RE.findall(blob))
    score += len(sig["tokens"] & blob_tokens) * 2.5

    return score


def parse_rfq_text(raw_text: str, db_path: Path | None = None) -> ParsedRFQ:
    """Parse raw Hinglish / pasted IndiaMART RFQ deterministically in zero-LLM mode."""
    hubs = get_all_hubs(db_path)
    skus = get_all_skus(db_path)

    hub_aliases: list[tuple[str, str]] = []
    for h in hubs:
        hub_aliases.append((h["hub_name"], h["hub_name"]))
        for a in h["aliases"].split():
            hub_aliases.append((a, h["hub_name"]))

    step1 = _normalize_indian_numbers(raw_text.strip())
    step2 = _reduce_self_corrections(step1, hub_aliases)

    buyer_city, transit_days = _extract_hub(step2, hubs)
    gst_mode = _extract_gst_mode(step2)
    global_discount_pct, _ = _extract_discount_and_target_price(step2)

    clause_texts = _split_line_clauses(step2)
    parsed_clauses: list[ParsedLineClause] = []

    for c_text in clause_texts:
        size_hint = _extract_size_hint(c_text)
        signals = _prepare_clause_signals(c_text, size_hint)
        best_sku = None
        best_score = -1e9
        for sku in skus:
            sc = _score_sku_match(c_text, size_hint, sku, signals=signals)
            if sc > best_score:
                best_score = sc
                best_sku = sku

        if best_sku is None:
            best_sku = skus[0]
            best_score = 10.0

        qty, unit = _extract_qty_and_unit(c_text, best_sku)
        c_disc, c_target = _extract_discount_and_target_price(c_text)
        applied_disc = c_disc if c_disc > 0 else global_discount_pct

        confidence = max(0.55, min(0.99, round(best_score / 115.0, 2)))
        parsed_clauses.append(
            ParsedLineClause(
                raw_clause=c_text,
                normalized_clause=f"{qty:g} {unit} · {best_sku['name']} ({best_sku['sku_code']})",
                sku=best_sku,
                requested_qty=qty,
                requested_unit=unit,
                discount_pct=applied_disc,
                target_unit_price_inr=c_target,
                matched_confidence=confidence,
            )
        )

    return ParsedRFQ(
        raw_text=raw_text,
        buyer_city=buyer_city,
        transit_days=transit_days,
        gst_mode=gst_mode,
        global_discount_pct=global_discount_pct,
        clauses=parsed_clauses,
    )


def parse_rate_update_command(command_text: str) -> dict[str, Any] | None:
    """Parse spoken/typed cost update commands like 'SS 304 rate update 255 kar do'."""
    normalized = _normalize_indian_numbers(command_text.strip())
    low = normalized.lower()

    has_action = any(kw in low for kw in ("rate", "cost", "price", "update", "kar do", "kardo", "bhaav", "set", "reset", "refresh"))
    if not has_action:
        return None

    # Exclude grade numbers / HSN codes / sqmm from rate value lookup
    cleaned_for_num = re.sub(r"\b(?:ss|grade)\s*(?:304l?|316l?|202)\b", " ", low)
    cleaned_for_num = re.sub(r"\b(?:is\s*1239|astm\s*a312|hsn\s*\d+|sch(?:edule)?\s*\d+)\b", " ", cleaned_for_num)
    cleaned_for_num = re.sub(r"\b(?:304l?|316l?|202)\b", " ", cleaned_for_num)
    cleaned_for_num = re.sub(r"\b\d+\s*sqmm\b", " ", cleaned_for_num)

    nums = re.findall(r"\b(\d+(?:\.\d+)?)\b", cleaned_for_num)
    if not nums:
        return None
    new_cost = float(nums[-1])
    if new_cost <= 0:
        return None

    grade_match: str | None = None
    category_match: str | None = None

    if "316l" in low:
        grade_match = "SS 316L"
    elif "316" in low:
        grade_match = "SS 316"
    elif "304l" in low:
        grade_match = "SS 304L"
    elif "304" in low:
        grade_match = "SS 304"
    elif "copper" in low or "xlpe" in low or "cable" in low:
        category_match = "cable"
        if "copper" in low or "cu" in low:
            grade_match = "XLPE Cu"
    elif "carton" in low or "box" in low or "corrugated" in low:
        category_match = "packaging"
    elif "flange" in low or "fitting" in low:
        category_match = "fitting"
    elif "ms" in re.findall(r"\b\w+\b", low) or "mild steel" in low:
        grade_match = "IS 1239"

    if not grade_match and not category_match:
        return None

    return {
        "grade_match": grade_match,
        "category_match": category_match,
        "new_cost_inr": new_cost,
        "command_text": command_text,
    }
