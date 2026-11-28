"""SQLite 3 WAL + FTS5 Cost Vault, deterministic 160-SKU seed & persistence layer."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "setu.db"


def get_db_path() -> Path:
    env_path = (os.getenv("SETU_DB_PATH") or os.getenv("BHAAVBOL_DB_PATH") or "").strip()
    path = Path(env_path) if env_path else DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    target = db_path or get_db_path()
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS skus (
    sku_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    sku_code          TEXT NOT NULL UNIQUE,
    name              TEXT NOT NULL,
    category          TEXT NOT NULL CHECK (category IN ('pipe','fitting','cable','packaging')),
    grade_or_spec     TEXT NOT NULL,
    size_label        TEXT NOT NULL,
    od_mm             REAL,
    wt_mm             REAL,
    kg_per_meter      REAL NOT NULL DEFAULT 0,
    std_pack_length   REAL NOT NULL DEFAULT 1,
    unit_base         TEXT NOT NULL CHECK (unit_base IN ('kg','meter','pcs','coil')),
    hsn_code          TEXT NOT NULL,
    gst_rate          REAL NOT NULL,
    factory_cost_inr  REAL NOT NULL,
    list_price_inr    REAL NOT NULL,
    floor_margin_pct  REAL NOT NULL,
    moq               REAL NOT NULL DEFAULT 1,
    supplier_vendor   TEXT NOT NULL,
    rate_updated_at   TEXT NOT NULL,
    search_aliases    TEXT NOT NULL DEFAULT ''
);

CREATE VIRTUAL TABLE IF NOT EXISTS skus_fts USING fts5(
    sku_code,
    name,
    category,
    grade_or_spec,
    size_label,
    hsn_code,
    search_aliases,
    content='skus',
    content_rowid='sku_id',
    tokenize='unicode61 remove_diacritics 2'
);

CREATE TRIGGER IF NOT EXISTS skus_ai AFTER INSERT ON skus BEGIN
    INSERT INTO skus_fts(rowid, sku_code, name, category, grade_or_spec, size_label, hsn_code, search_aliases)
    VALUES (new.sku_id, new.sku_code, new.name, new.category, new.grade_or_spec, new.size_label, new.hsn_code, new.search_aliases);
END;

CREATE TRIGGER IF NOT EXISTS skus_ad AFTER DELETE ON skus BEGIN
    INSERT INTO skus_fts(skus_fts, rowid, sku_code, name, category, grade_or_spec, size_label, hsn_code, search_aliases)
    VALUES ('delete', old.sku_id, old.sku_code, old.name, old.category, old.grade_or_spec, old.size_label, old.hsn_code, old.search_aliases);
END;

CREATE TRIGGER IF NOT EXISTS skus_au AFTER UPDATE ON skus BEGIN
    INSERT INTO skus_fts(skus_fts, rowid, sku_code, name, category, grade_or_spec, size_label, hsn_code, search_aliases)
    VALUES ('delete', old.sku_id, old.sku_code, old.name, old.category, old.grade_or_spec, old.size_label, old.hsn_code, old.search_aliases);
    INSERT INTO skus_fts(rowid, sku_code, name, category, grade_or_spec, size_label, hsn_code, search_aliases)
    VALUES (new.sku_id, new.sku_code, new.name, new.category, new.grade_or_spec, new.size_label, new.hsn_code, new.search_aliases);
END;

CREATE TABLE IF NOT EXISTS freight_hubs (
    hub_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    hub_name          TEXT NOT NULL UNIQUE,
    aliases           TEXT NOT NULL,
    ftl_rate_per_kg   REAL NOT NULL,
    ltl_multiplier    REAL NOT NULL DEFAULT 1.25,
    min_freight_inr   REAL NOT NULL DEFAULT 1200.0,
    transit_days      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS quotes (
    quote_id          TEXT PRIMARY KEY,
    created_at        TEXT NOT NULL,
    raw_input_text    TEXT NOT NULL,
    buyer_city        TEXT NOT NULL,
    gst_mode          TEXT NOT NULL CHECK (gst_mode IN ('extra','inclusive')),
    guard_status      TEXT NOT NULL CHECK (guard_status IN ('GREEN_READY','AMBER_LOCKED')),
    guard_reasons_json TEXT NOT NULL,
    dispatched        INTEGER NOT NULL DEFAULT 0,
    override_approved INTEGER NOT NULL DEFAULT 0,
    override_note     TEXT,
    desk_payload_json TEXT NOT NULL,
    buyer_payload_json TEXT NOT NULL
);
"""


# ASTM A312 verified dimensions & weight/meter table
PIPE_SIZES: list[tuple[str, str, str, float, dict[str, tuple[float, float]]]] = [
    # (inch_label, nb_label, compact_tag, od_mm, {sched: (wt_mm, kg_per_m)})
    ("0.5 inch", "15 NB", "0.5in 15nb half inch", 21.3, {"Sch 10": (2.11, 0.80), "Sch 40": (2.77, 1.27), "Sch 80": (3.73, 1.62)}),
    ("1 inch", "25 NB", "1in 25nb one inch", 33.4, {"Sch 10": (2.77, 1.47), "Sch 40": (3.38, 2.50), "Sch 80": (4.55, 3.24)}),
    ("1.5 inch", "40 NB", "1.5in 40nb one half inch", 48.3, {"Sch 10": (2.77, 2.18), "Sch 40": (3.68, 4.05), "Sch 80": (5.08, 5.41)}),
    ("2 inch", "50 NB", "2in 50nb two inch 50mm", 60.3, {"Sch 10": (2.77, 3.03), "Sch 40": (3.91, 5.44), "Sch 80": (5.54, 7.48)}),
    ("3 inch", "80 NB", "3in 80nb three inch 80mm", 88.9, {"Sch 10": (3.05, 5.28), "Sch 40": (5.49, 10.25), "Sch 80": (7.62, 13.89)}),
    ("4 inch", "100 NB", "4in 100nb four inch 100mm", 114.3, {"Sch 10": (3.05, 6.82), "Sch 40": (6.02, 16.07), "Sch 80": (8.56, 22.32)}),
]

FREIGHT_HUB_SEEDS: list[tuple[str, str, float, float, float, str]] = [
    ("Ex-Works", "ex works exworks ex godown pickup self pickup", 0.0, 1.0, 0.0, "Same Day Pickup"),
    ("Bhiwandi", "bhiwandi biwandi bhivandi bhivndi dbhiwandi dbivandi dhivandi vivandi viwandi thane mumbai kalyan भिवंडी भिवांडी", 2.10, 1.25, 1200.0, "Next Day"),
    ("Taloja", "taloja navi mumbai panvel midc", 1.95, 1.25, 1200.0, "Next Day"),
    ("Chakan", "chakan chakkan chakna chakana chakkna chakhna choke on pune bhosari pimpri chinchwad midc चाकन पुणे", 2.40, 1.25, 1500.0, "1-2 Days"),
    ("Peenya", "peenya peena pina pinya bengaluru bangalore blr bommasandra पीन्या बेंगलुरु", 3.80, 1.25, 2200.0, "2-3 Days"),
    ("Vapi", "vapi ankleshwar gujarat silvassa daman", 2.30, 1.25, 1400.0, "1-2 Days"),
    ("Faridabad", "faridabad noida delhi ncr okhla ballabgarh", 4.20, 1.25, 2500.0, "3-4 Days"),
    ("Manesar", "manesar mansero manseero mansera manseera मनसीरो मानेसर मानसर gurugram gurgaon imt bawal", 4.30, 1.25, 2500.0, "3-4 Days"),
    ("Morbi", "morbi rajkot sanand ahmedabad gujarat", 3.40, 1.25, 2000.0, "2-3 Days"),
    ("Coimbatore", "coimbatore tirupur sriperumbudur chennai", 4.45, 1.25, 2600.0, "3-4 Days"),
]


def _iso_days_ago(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).replace(microsecond=0).isoformat()


def _build_seed_skus() -> list[tuple[Any, ...]]:
    rows: list[tuple[Any, ...]] = []
    fresh_2d = _iso_days_ago(2)
    fresh_3d = _iso_days_ago(3)
    fresh_4d = _iso_days_ago(4)
    stale_9d = _iso_days_ago(9)
    stale_11d = _iso_days_ago(11)
    stale_12d = _iso_days_ago(12)

    # ------------------------------------------------------------------
    # 1. PIPES (84 SKUs exact)
    # ------------------------------------------------------------------
    # 1a. SS 304 ERW Welded Pipes (18 SKUs, HSN 7306, fresh 2d)
    for size_in, nb, tags, od, scheds in PIPE_SIZES:
        for sched, (wt, kg_m) in scheds.items():
            code = f"PIPE-SS304-ERW-{nb.replace(' ', '')}-{sched.replace(' ', '').upper()}"
            base_cost = 248.0 if sched == "Sch 40" else (256.0 if sched == "Sch 10" else 262.0)
            list_px = 295.0 if sched == "Sch 40" else (305.0 if sched == "Sch 10" else 312.0)
            rows.append((
                code,
                f"SS 304 ERW Pipe {size_in} {sched}",
                "pipe",
                "SS 304",
                f"{size_in} {sched}",
                od,
                wt,
                kg_m,
                6.0,
                "kg",
                "7306",
                18.0,
                base_cost,
                list_px,
                12.0,
                100.0,
                "Jindal Stainless Hisar",
                fresh_2d,
                f"ss304 304 stainless erw welded pipe {tags} {sched.lower()} {sched.lower().replace(' ', '')} astm a312 7306",
            ))

    # 1b. SS 304 Seamless Pipes (18 SKUs, HSN 7304, fresh 3d)
    for size_in, nb, tags, od, scheds in PIPE_SIZES:
        for sched, (wt, kg_m) in scheds.items():
            code = f"PIPE-SS304-SMLS-{nb.replace(' ', '')}-{sched.replace(' ', '').upper()}"
            base_cost = 282.0 if sched == "Sch 40" else 296.0
            list_px = 335.0 if sched == "Sch 40" else 350.0
            rows.append((
                code,
                f"SS 304 Seamless Pipe {size_in} {sched}",
                "pipe",
                "SS 304 Seamless",
                f"{size_in} {sched}",
                od,
                wt,
                kg_m,
                6.0,
                "kg",
                "7304",
                18.0,
                base_cost,
                list_px,
                12.0,
                100.0,
                "Ratnamani Metals & Tubes",
                fresh_3d,
                f"ss304 304 seamless smls pipe {tags} {sched.lower()} {sched.lower().replace(' ', '')} astm a312 7304",
            ))

    # 1c. SS 316 ERW Pipes (18 SKUs, HSN 7306, STALE 11d -> triggers AMBER_MARGIN_GUARD)
    for size_in, nb, tags, od, scheds in PIPE_SIZES:
        for sched, (wt, kg_m) in scheds.items():
            code = f"PIPE-SS316-ERW-{nb.replace(' ', '')}-{sched.replace(' ', '').upper()}"
            base_cost = 338.0 if sched == "Sch 40" else 352.0
            list_px = 398.0 if sched == "Sch 40" else 415.0
            rows.append((
                code,
                f"SS 316 ERW Pipe {size_in} {sched}",
                "pipe",
                "SS 316",
                f"{size_in} {sched}",
                od,
                wt,
                kg_m,
                6.0,
                "kg",
                "7306",
                18.0,
                base_cost,
                list_px,
                12.0,
                100.0,
                "Venus Pipes & Tubes",
                stale_11d,
                f"ss316 316 marine pipe erw {tags} {sched.lower()} {sched.lower().replace(' ', '')} astm a312 7306",
            ))

    # 1d. SS 316L Seamless Pharma Grade Pipes (12 SKUs, Sch 40 & Sch 80, HSN 7304, fresh 4d)
    for size_in, nb, tags, od, scheds in PIPE_SIZES:
        for sched in ("Sch 40", "Sch 80"):
            wt, kg_m = scheds[sched]
            code = f"PIPE-SS316L-SMLS-{nb.replace(' ', '')}-{sched.replace(' ', '').upper()}"
            rows.append((
                code,
                f"SS 316L Seamless Pipe {size_in} {sched}",
                "pipe",
                "SS 316L",
                f"{size_in} {sched}",
                od,
                wt,
                kg_m,
                6.0,
                "kg",
                "7304",
                18.0,
                385.0,
                455.0,
                12.0,
                100.0,
                "Tubacex Prakash India",
                fresh_4d,
                f"ss316l 316l pharma seamless smls pipe {tags} {sched.lower()} {sched.lower().replace(' ', '')} 7304",
            ))

    # 1e. Mild Steel IS 1239 & GI Pipes (18 SKUs, Light/Medium/Heavy, HSN 7306, fresh 2d)
    ms_classes = [
        ("IS 1239 Light", "Class A", 0.90, 64.0, 75.0, "Surya Roshni Steel"),
        ("IS 1239 Medium", "Class B", 1.00, 68.0, 79.0, "APL Apollo Steel"),
        ("GI IS 1239 Heavy", "Class C GI", 1.14, 78.0, 91.0, "Jindal Star GI"),
    ]
    for size_in, nb, tags, od, scheds in PIPE_SIZES:
        wt40, kg40 = scheds["Sch 40"]
        ms_base_kg = round(kg40 * 0.99, 2)  # 7.85 vs 7.93 steel density
        for grade, cls_label, mult, cost, list_px, vendor in ms_classes:
            code = f"PIPE-{cls_label.replace(' ', '').upper()}-{nb.replace(' ', '')}"
            rows.append((
                code,
                f"{grade} Pipe {size_in} {cls_label}",
                "pipe",
                grade,
                f"{size_in} {cls_label}",
                od,
                round(wt40 * mult, 2),
                round(ms_base_kg * mult, 2),
                6.0,
                "kg",
                "7306",
                18.0,
                cost,
                list_px,
                10.0,
                250.0,
                vendor,
                fresh_2d,
                f"ms mild steel gi galvanized black pipe is1239 {cls_label.lower()} {tags} 7306",
            ))

    # ------------------------------------------------------------------
    # 2. FITTINGS & FLANGES (32 SKUs exact, HSN 7307, unit_base='pcs', MOQ=10)
    # ------------------------------------------------------------------
    fitting_weights = {"0.5 inch": 0.65, "1 inch": 1.15, "1.5 inch": 1.65, "2 inch": 2.40, "3 inch": 4.10, "4 inch": 6.20}
    # 2a. SS 304 Slip-On Flanges ASA 150 (6 SKUs)
    for idx, (size_in, nb, tags, od, _) in enumerate(PIPE_SIZES):
        cost = round(240.0 + idx * 145.0, 2)
        list_px = round(cost * 1.24, 2)
        rows.append((
            f"FIT-SS304-SOF-{nb.replace(' ', '')}",
            f"SS 304 Slip-On Flange {size_in} ASA 150",
            "fitting",
            "SS 304",
            f"{size_in} Flange ASA 150",
            od,
            None,
            fitting_weights[size_in],
            1.0,
            "pcs",
            "7307",
            18.0,
            cost,
            list_px,
            14.0,
            10.0,
            "Chaudhary Forge Chakan",
            fresh_3d,
            f"flange sorf slip on flange ss304 304 asa150 fitting {tags} 7307",
        ))

    # 2b. SS 304 Weld-Neck Flanges ASA 150 (6 SKUs)
    for idx, (size_in, nb, tags, od, _) in enumerate(PIPE_SIZES):
        cost = round(320.0 + idx * 185.0, 2)
        list_px = round(cost * 1.25, 2)
        rows.append((
            f"FIT-SS304-WNF-{nb.replace(' ', '')}",
            f"SS 304 Weld-Neck Flange {size_in} ASA 150",
            "fitting",
            "SS 304",
            f"{size_in} WNRF ASA 150",
            od,
            None,
            round(fitting_weights[size_in] * 1.25, 2),
            1.0,
            "pcs",
            "7307",
            18.0,
            cost,
            list_px,
            14.0,
            10.0,
            "Chaudhary Forge Chakan",
            fresh_3d,
            f"weld neck wnrf flange ss304 304 asa150 {tags} 7307",
        ))

    # 2c. SS 316 Blind Flanges ASA 300 (6 SKUs, STALE 9d)
    for idx, (size_in, nb, tags, od, _) in enumerate(PIPE_SIZES):
        cost = round(410.0 + idx * 230.0, 2)
        list_px = round(cost * 1.25, 2)
        rows.append((
            f"FIT-SS316-BLF-{nb.replace(' ', '')}",
            f"SS 316 Blind Flange {size_in} ASA 300",
            "fitting",
            "SS 316",
            f"{size_in} Blind ASA 300",
            od,
            None,
            round(fitting_weights[size_in] * 1.4, 2),
            1.0,
            "pcs",
            "7307",
            18.0,
            cost,
            list_px,
            14.0,
            10.0,
            "Pradeep Metals Navi Mumbai",
            stale_9d,
            f"blind flange blrf ss316 316 asa300 {tags} 7307",
        ))

    # 2d. SS 304 90-Deg Elbows (6 SKUs)
    for idx, (size_in, nb, tags, od, _) in enumerate(PIPE_SIZES):
        cost = round(145.0 + idx * 125.0, 2)
        list_px = round(cost * 1.26, 2)
        rows.append((
            f"FIT-SS304-ELB-{nb.replace(' ', '')}",
            f"SS 304 90-Deg Elbow {size_in} Sch 40",
            "fitting",
            "SS 304",
            f"{size_in} 90 Deg Elbow",
            od,
            None,
            round(fitting_weights[size_in] * 0.7, 2),
            1.0,
            "pcs",
            "7307",
            18.0,
            cost,
            list_px,
            14.0,
            10.0,
            "Fitweld Engineering Vasai",
            fresh_2d,
            f"elbow bend 90 deg buttweld ss304 304 fitting {tags} 7307",
        ))

    # 2e. SS 304 Equal Tees (4 SKUs) & SS 316 Socket-Weld Flanges (4 SKUs)
    for idx, (size_in, nb, tags, od, _) in enumerate(PIPE_SIZES[1:5]):  # 1", 1.5", 2", 3"
        cost_t = round(230.0 + idx * 180.0, 2)
        rows.append((
            f"FIT-SS304-TEE-{nb.replace(' ', '')}",
            f"SS 304 Equal Tee {size_in} Sch 40",
            "fitting",
            "SS 304",
            f"{size_in} Equal Tee",
            od,
            None,
            round(fitting_weights[size_in] * 0.9, 2),
            1.0,
            "pcs",
            "7307",
            18.0,
            cost_t,
            round(cost_t * 1.25, 2),
            14.0,
            10.0,
            "Fitweld Engineering Vasai",
            fresh_2d,
            f"equal tee fitting buttweld ss304 304 {tags} 7307",
        ))
        cost_s = round(310.0 + idx * 190.0, 2)
        rows.append((
            f"FIT-SS316-SWF-{nb.replace(' ', '')}",
            f"SS 316 Socket-Weld Flange {size_in} ASA 150",
            "fitting",
            "SS 316",
            f"{size_in} SW Flange ASA 150",
            od,
            None,
            round(fitting_weights[size_in] * 1.1, 2),
            1.0,
            "pcs",
            "7307",
            18.0,
            cost_s,
            round(cost_s * 1.25, 2),
            14.0,
            10.0,
            "Pradeep Metals Navi Mumbai",
            stale_9d,
            f"socket weld swrf flange ss316 316 asa150 {tags} 7307",
        ))

    # ------------------------------------------------------------------
    # 3. INDUSTRIAL CABLES (28 SKUs exact, HSN 8544, 18% GST)
    # ------------------------------------------------------------------
    sqmm_list = [
        (10, 1.35, 360.0),
        (16, 1.85, 510.0),
        (25, 2.60, 790.0),
        (35, 3.30, 1060.0),
        (50, 4.40, 1460.0),
        (70, 5.90, 1980.0),
        (95, 7.60, 2650.0),
    ]
    # 3a. XLPE Copper Armoured (3 core types x 7 sizes = 21 SKUs, ALL STALE 12d!)
    for core_label, core_mult in [("2 Core", 0.62), ("3.5 Core", 0.92), ("4 Core", 1.0)]:
        for sqmm, wt_m, base_cost in sqmm_list:
            cost = round(base_cost * core_mult, 2)
            list_px = round(cost * 1.18, 2)
            rows.append((
                f"CAB-CU-{core_label.replace(' ', '').upper()}-{sqmm}SQMM",
                f"XLPE Copper Armoured Cable {core_label} {sqmm} sqmm",
                "cable",
                f"XLPE Cu {core_label}",
                f"{core_label} {sqmm} sqmm",
                None,
                None,
                round(wt_m * core_mult, 2),
                100.0,
                "meter",
                "8544",
                18.0,
                cost,
                list_px,
                11.0,
                100.0,
                "Polycab Halol Plant",
                stale_12d,
                f"xlpe copper cu armoured power cable polycab {core_label.lower()} {sqmm}sqmm {sqmm} sqmm coil 8544",
            ))

    # 3b. XLPE Aluminium Armoured 4 Core (7 SKUs, fresh 3d)
    for sqmm, wt_m, cu_cost in sqmm_list:
        cost = round(cu_cost * 0.28, 2)
        list_px = round(cost * 1.20, 2)
        rows.append((
            f"CAB-AL-4CORE-{sqmm}SQMM",
            f"XLPE Aluminium Armoured Cable 4 Core {sqmm} sqmm",
            "cable",
            "XLPE Al 4 Core",
            f"4 Core {sqmm} sqmm",
            None,
            None,
            round(wt_m * 0.55, 2),
            100.0,
            "meter",
            "8544",
            18.0,
            cost,
            list_px,
            12.0,
            100.0,
            "KEI Industries Bhiwadi",
            fresh_3d,
            f"xlpe aluminium alu armoured power cable 4 core {sqmm}sqmm {sqmm} sqmm kei 8544",
        ))

    # ------------------------------------------------------------------
    # 4. CORRUGATED PACKAGING CARTONS (16 SKUs exact, HSN 4819 -> 5% GST!!)
    # ------------------------------------------------------------------
    carton_specs = [
        ("3-Ply", "12x10x8", 0.32, 18.0, 24.0),
        ("3-Ply", "14x10x10", 0.38, 21.0, 28.0),
        ("3-Ply", "16x12x10", 0.45, 25.0, 33.0),
        ("3-Ply", "18x12x10", 0.50, 28.0, 36.0),
        ("5-Ply", "12x10x8", 0.48, 24.0, 32.0),
        ("5-Ply", "16x12x10", 0.68, 34.0, 44.0),
        ("5-Ply", "18x12x12", 0.82, 41.0, 52.0),
        ("5-Ply", "20x14x12", 0.96, 48.0, 61.0),
        ("5-Ply", "20x16x14", 1.10, 54.0, 69.0),
        ("5-Ply", "24x18x14", 1.28, 62.0, 79.0),
        ("7-Ply", "18x12x12", 1.15, 55.0, 70.0),
        ("7-Ply", "20x16x14", 1.40, 66.0, 84.0),
        ("7-Ply", "24x18x18", 1.75, 82.0, 105.0),
        ("7-Ply", "24x20x20", 2.05, 95.0, 122.0),
        ("5-Ply", "15x15x15", 0.90, 45.0, 58.0),
        ("3-Ply", "10x8x6", 0.22, 13.0, 18.0),
    ]
    for ply, dims, wt_pc, cost, list_px in carton_specs:
        code = f"PKG-{ply.replace('-', '').upper()}-{dims}"
        rows.append((
            code,
            f"{ply} Corrugated Carton Box {dims}",
            "packaging",
            f"{ply} Kraft",
            f"{dims} inch {ply}",
            None,
            None,
            wt_pc,
            1.0,
            "pcs",
            "4819",
            5.0,  # Explicit verified 5% GST slab for HSN 4819
            cost,
            list_px,
            15.0,
            100.0,
            "Shree Laxmi Corrugators Vapi",
            fresh_2d,
            f"corrugated carton box packing master box {ply.lower()} {ply.lower().replace('-', '')} {dims} 4819 kraft",
        ))

    assert len(rows) == 160, f"Seed invariant failed: expected 160 SKUs, built {len(rows)}"
    return rows


def init_db(db_path: Path | None = None) -> None:
    """Create tables/FTS5/triggers if absent and idempotently seed 160 SKUs & 10 freight hubs."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        sku_count = conn.execute("SELECT COUNT(*) FROM skus").fetchone()[0]
        if sku_count == 0:
            rows = _build_seed_skus()
            conn.executemany(
                """
                INSERT INTO skus (
                    sku_code, name, category, grade_or_spec, size_label,
                    od_mm, wt_mm, kg_per_meter, std_pack_length, unit_base,
                    hsn_code, gst_rate, factory_cost_inr, list_price_inr,
                    floor_margin_pct, moq, supplier_vendor, rate_updated_at, search_aliases
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
        hub_count = conn.execute("SELECT COUNT(*) FROM freight_hubs").fetchone()[0]
        if hub_count == 0:
            conn.executemany(
                """
                INSERT INTO freight_hubs (
                    hub_name, aliases, ftl_rate_per_kg, ltl_multiplier, min_freight_inr, transit_days
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                FREIGHT_HUB_SEEDS,
            )
        else:
            # Refresh alias strings idempotently so persisted Docker volumes pick up new ASR typos
            conn.executemany(
                "UPDATE freight_hubs SET aliases = ? WHERE hub_name = ?",
                [(aliases, hub_name) for hub_name, aliases, *_ in FREIGHT_HUB_SEEDS],
            )
        conn.commit()
    finally:
        conn.close()


def compute_rate_age_days(iso_ts: str) -> int:
    try:
        dt = datetime.fromisoformat(iso_ts)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = datetime.now(timezone.utc) - dt
        return max(0, int(delta.total_seconds() // 86400))
    except Exception:
        return 0


def row_to_sku_dict(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    age = compute_rate_age_days(d["rate_updated_at"])
    d["rate_age_days"] = age
    d["stale_flag"] = age > 7
    list_px = float(d["list_price_inr"])
    cost_px = float(d["factory_cost_inr"])
    d["current_margin_pct"] = round(((list_px - cost_px) / list_px) * 100.0, 2) if list_px > 0 else 0.0
    return d


def list_skus(
    query: str = "",
    category: str = "",
    stale_only: bool = False,
    limit: int = 200,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        clean_q = " ".join("".join(ch if ch.isalnum() or ch in " .-" else " " for ch in query).split())
        if clean_q:
            tokens = [f"{tok}*" for tok in clean_q.split() if tok]
            fts_expr = " AND ".join(tokens)
            try:
                rows = conn.execute(
                    """
                    SELECT s.* FROM skus s
                    JOIN skus_fts f ON s.sku_id = f.rowid
                    WHERE skus_fts MATCH ?
                    ORDER BY bm25(skus_fts), s.sku_id
                    LIMIT ?
                    """,
                    (fts_expr, limit),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = conn.execute("SELECT * FROM skus ORDER BY sku_id LIMIT ?", (limit,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM skus ORDER BY sku_id LIMIT ?", (limit,)).fetchall()

        results = [row_to_sku_dict(r) for r in rows]
        if category:
            results = [r for r in results if r["category"] == category]
        if stale_only:
            results = [r for r in results if r["stale_flag"]]
        return results
    finally:
        conn.close()


def get_sku(sku_id: int, db_path: Path | None = None) -> dict[str, Any] | None:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM skus WHERE sku_id = ?", (sku_id,)).fetchone()
        return row_to_sku_dict(row) if row else None
    finally:
        conn.close()


def get_all_skus(db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT * FROM skus ORDER BY sku_id").fetchall()
        return [row_to_sku_dict(r) for r in rows]
    finally:
        conn.close()


def get_all_hubs(db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT * FROM freight_hubs ORDER BY hub_id").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_sku_rate(
    sku_id: int,
    factory_cost_inr: float,
    list_price_inr: float | None = None,
    db_path: Path | None = None,
) -> dict[str, Any] | None:
    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    conn = get_connection(db_path)
    try:
        existing = conn.execute("SELECT * FROM skus WHERE sku_id = ?", (sku_id,)).fetchone()
        if not existing:
            return None
        new_list = float(list_price_inr) if list_price_inr is not None else float(existing["list_price_inr"])
        conn.execute(
            """
            UPDATE skus
            SET factory_cost_inr = ?, list_price_inr = ?, rate_updated_at = ?
            WHERE sku_id = ?
            """,
            (round(float(factory_cost_inr), 2), round(new_list, 2), now_iso, sku_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM skus WHERE sku_id = ?", (sku_id,)).fetchone()
        return row_to_sku_dict(updated) if updated else None
    finally:
        conn.close()


def bulk_update_rate_by_filter(
    grade_match: str | None,
    category_match: str | None,
    new_cost_inr: float,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Update factory_cost_inr & reset rate_updated_at=NOW across matching vault rows."""
    now_iso = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT * FROM skus ORDER BY sku_id").fetchall()
        matched_ids: list[int] = []
        for r in rows:
            grade_l = r["grade_or_spec"].lower()
            name_l = r["name"].lower()
            cat_l = r["category"].lower()
            aliases_l = r["search_aliases"].lower()
            blob = f"{grade_l} {name_l} {aliases_l}"
            if category_match and cat_l != category_match:
                continue
            if grade_match:
                gm = grade_match.lower()
                if gm == "ss 304" and ("ss 304l" in grade_l or "304l" in grade_l):
                    continue
                if gm == "ss 316" and ("ss 316l" in grade_l or "316l" in grade_l):
                    continue
                if gm not in blob:
                    continue
            matched_ids.append(r["sku_id"])

        for sid in matched_ids:
            row = conn.execute("SELECT list_price_inr, floor_margin_pct FROM skus WHERE sku_id = ?", (sid,)).fetchone()
            cur_list = float(row["list_price_inr"])
            floor_pct = float(row["floor_margin_pct"]) / 100.0
            # Preserve existing list price unless raised cost exceeds sustainable list price
            min_safe_list = round(new_cost_inr / max(0.05, 1.0 - floor_pct - 0.04), 2)
            target_list = cur_list if ((cur_list - new_cost_inr) / max(cur_list, 1.0)) >= floor_pct else min_safe_list
            conn.execute(
                "UPDATE skus SET factory_cost_inr = ?, list_price_inr = ?, rate_updated_at = ? WHERE sku_id = ?",
                (round(new_cost_inr, 2), target_list, now_iso, sid),
            )
        conn.commit()
        if not matched_ids:
            return []
        placeholders = ",".join("?" for _ in matched_ids)
        updated_rows = conn.execute(f"SELECT * FROM skus WHERE sku_id IN ({placeholders})", matched_ids).fetchall()
        return [row_to_sku_dict(r) for r in updated_rows]
    finally:
        conn.close()


def next_quote_id(db_path: Path | None = None) -> str:
    conn = get_connection(db_path)
    try:
        cnt = conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0]
        return f"QUO-2026-{cnt + 1:04d}"
    finally:
        conn.close()


def save_quote(record: dict[str, Any], db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            INSERT INTO quotes (
                quote_id, created_at, raw_input_text, buyer_city, gst_mode,
                guard_status, guard_reasons_json, dispatched, override_approved,
                override_note, desk_payload_json, buyer_payload_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["quote_id"],
                record["created_at"],
                record["raw_input_text"],
                record["buyer_city"],
                record["gst_mode"],
                record["guard_status"],
                record["guard_reasons_json"],
                1 if record.get("dispatched") else 0,
                1 if record.get("override_approved") else 0,
                record.get("override_note"),
                record["desk_payload_json"],
                record["buyer_payload_json"],
            ),
        )
        conn.commit()
    finally:
        conn.close()


def get_quote(quote_id: str, db_path: Path | None = None) -> dict[str, Any] | None:
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT * FROM quotes WHERE quote_id = ?", (quote_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_quote_dispatch(
    quote_id: str,
    dispatched: bool,
    override_approved: bool,
    override_note: str | None,
    desk_payload_json: str,
    db_path: Path | None = None,
) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            UPDATE quotes
            SET dispatched = ?, override_approved = ?, override_note = ?, desk_payload_json = ?
            WHERE quote_id = ?
            """,
            (
                1 if dispatched else 0,
                1 if override_approved else 0,
                override_note,
                desk_payload_json,
                quote_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()
