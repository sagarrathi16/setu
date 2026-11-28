"""Deterministic Hinglish Spec Parser tests (>= 25 distinct edge cases & arbitrary phrasings)."""

from __future__ import annotations

from pathlib import Path
import time
import pytest

from backend.parser import parse_rate_update_command, parse_rfq_text


@pytest.mark.parametrize(
    "raw_text,exp_sku_substr,exp_qty,exp_unit,exp_city,exp_gst",
    [
        # 1-5: Self-corrections on quantity, grade, schedule, city, & GST mode
        ("SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive", "SS304-ERW-50NB-SCH40", 800.0, "meter", "Bhiwandi", "inclusive"),
        ("316 nahi SS 304 seamless pipe 1 inch Sch 80 150 mtr Peenya", "SS304-SMLS-25NB-SCH80", 150.0, "meter", "Peenya", "extra"),
        ("SS 304 2 inch pipe Sch 40 nahi Sch 80, 300 meter Chakan", "SS304-ERW-50NB-SCH80", 300.0, "meter", "Chakan", "extra"),
        ("SS 304 pipe 50nb 200 mtr Peenya nahi Bhiwandi bhejo GST inclusive nahi extra", "SS304-ERW-50NB-SCH40", 200.0, "meter", "Bhiwandi", "extra"),
        ("500 kg cancel 1.5 ton MS pipe IS 1239 medium 2 inch Vapi", "CLASSB-50NB", 1.5, "ton", "Vapi", "extra"),
        # 6-10: Indian numerals (k, hazar, lakh, Hindi words, dedh/dhai)
        ("5-Ply corrugated carton box 18x12x12, 2 hazar pcs Chakan HSN 4819 GST extra", "PKG-5PLY-18x12x12", 2000.0, "pcs", "Chakan", "extra"),
        ("3-Ply box 12x10x8 do hazar pcs Morbi delivery", "PKG-3PLY-12x10x8", 2000.0, "pcs", "Morbi", "extra"),
        ("7-Ply heavy box 24x18x18 1.5k pcs Faridabad", "PKG-7PLY-24x18x18", 1500.0, "pcs", "Faridabad", "extra"),
        ("XLPE Copper Armoured 4 Core 25 sqmm cable teen coil Peenya", "CAB-CU-4CORE-25SQMM", 3.0, "coil", "Peenya", "extra"),
        ("SS 304 3 inch Sch 40 pipe dhai ton Manesar", "SS304-ERW-80NB-SCH40", 2.5, "ton", "Manesar", "extra"),
        ("Triton SS304 3-inch SCH40 pipe मनसीरो भेजू.", "SS304-ERW-80NB-SCH40", 2.5, "ton", "Manesar", "extra"),
        # 11-15: Dimensions aliases (50nb, 2", 40nb, 100mm, half inch)
        ("Need 50nb 304 welded pipe schedule 40 400 meters for Taloja site", "SS304-ERW-50NB-SCH40", 400.0, "meter", "Taloja", "extra"),
        ('Urgent RFQ: 4" SS 316L seamless sch 40 pipe, 60 lengths, Coimbatore', "SS316L-SMLS-100NB-SCH40", 60.0, "length", "Coimbatore", "extra"),
        ("40nb SS 304 slip-on flange ASA 150, pachas pcs Chakan", "FIT-SS304-SOF-40NB", 50.0, "pcs", "Chakan", "extra"),
        ("half inch SS 304 elbow 90 deg 250 nos Bhiwandi", "FIT-SS304-ELB-15NB", 250.0, "pcs", "Bhiwandi", "extra"),
        ("100mm GI pipe Class C 500 mtr Ex-Works", "CLASSCGI-100NB", 500.0, "meter", "Ex-Works", "extra"),
        # 16-20: Fuzzy city misspellings & arbitrary Hinglish word order
        ("biwandi deliver kar do 1.5 inch ss304 pipe sch10 600 mtr", "SS304-ERW-40NB-SCH10", 600.0, "meter", "Bhiwandi", "extra"),
        ("pinya site ke liye 300 mtr 25 sqmm copper armoured 4 core xlpe", "CAB-CU-4CORE-25SQMM", 300.0, "meter", "Peenya", "extra"),
        ("gst incl rate do, ss 304 weld neck flange 2 inch, 40 pcs bhivandi", "FIT-SS304-WNF-50NB", 40.0, "pcs", "Bhiwandi", "inclusive"),
        ("SS 316 Blind Flange 3 inch ASA 300 chahiye 15 nos Chakan", "FIT-SS316-BLF-80NB", 15.0, "pcs", "Chakan", "extra"),
        ("Aluminium 4 core 50 sqmm armoured XLPE cable 800m Vapi", "CAB-AL-4CORE-50SQMM", 800.0, "meter", "Vapi", "extra"),
        ("XLPE copper armored 4 core 25 square mm cable 250 meter Peena delivery, GST extra", "CAB-CU-4CORE-25SQMM", 250.0, "meter", "Peenya", "extra"),
        # 21-25: lakh scale, length corrections, lowercase no punctuation, Equal Tee, seamless HSN 7304
        ("5-Ply carton 20x16x14 0.1L pcs Bhiwandi", "PKG-5PLY-20x16x14", 10000.0, "pcs", "Bhiwandi", "extra"),
        ("400 meter not 750 meter 1 in ss 304 sch 40 erw pipe bhiwandi incl", "SS304-ERW-25NB-SCH40", 750.0, "meter", "Bhiwandi", "inclusive"),
        ("2 inch ss 304 equal tee 30 pcs peenya gst extra", "FIT-SS304-TEE-50NB", 30.0, "pcs", "Peenya", "extra"),
        ("SS 304 pipe HSN 7304 1 inch Sch 40 300 mtr Taloja", "SS304-SMLS-25NB-SCH40", 300.0, "meter", "Taloja", "extra"),
        ("1.5 inch ss316 socket weld flange 12 pcs Chakan", "FIT-SS316-SWF-40NB", 12.0, "pcs", "Chakan", "extra"),
    ],
)
def test_unseen_hinglish_rfq_matrix(
    isolated_db: Path,
    raw_text: str,
    exp_sku_substr: str,
    exp_qty: float,
    exp_unit: str,
    exp_city: str,
    exp_gst: str,
):
    res = parse_rfq_text(raw_text, db_path=isolated_db)
    assert res.buyer_city == exp_city
    assert res.gst_mode == exp_gst
    assert len(res.clauses) == 1
    line = res.clauses[0]
    assert exp_sku_substr in line.sku["sku_code"], f"Expected {exp_sku_substr}, got {line.sku['sku_code']}"
    assert line.requested_qty == pytest.approx(exp_qty)
    assert line.requested_unit == exp_unit


def test_multiline_whatsapp_indiamart_dump_extraction(isolated_db: Path):
    raw = (
        "SS 304 pipe 1 inch Sch 40 120 meter + "
        "4 pcs SS 304 2 inch Flange + "
        "500 pcs 5-Ply corrugated carton 18x12x12, Chakan delivery, 12% discount"
    )
    res = parse_rfq_text(raw, db_path=isolated_db)
    assert res.buyer_city == "Chakan"
    assert len(res.clauses) == 3
    codes = [c.sku["sku_code"] for c in res.clauses]
    assert "PIPE-SS304-ERW-25NB-SCH40" in codes[0]
    assert "FIT-SS304-SOF-50NB" in codes[1]
    assert "PKG-5PLY-18x12x12" in codes[2]
    assert res.clauses[0].discount_pct == pytest.approx(12.0)


def test_discount_and_target_unit_price_parsing(isolated_db: Path):
    res = parse_rfq_text("SS 304 2 inch Sch 40 200 mtr @ 242 Bhiwandi GST inclusive", db_path=isolated_db)
    assert res.clauses[0].target_unit_price_inr == pytest.approx(242.0)
    assert res.gst_mode == "inclusive"

    res2 = parse_rfq_text("SS 304 pipe 2 inch Sch 40 200 mtr, 5% nahi 15% discount de do", db_path=isolated_db)
    assert res2.clauses[0].discount_pct == pytest.approx(15.0)


@pytest.mark.parametrize(
    "cmd,exp_grade,exp_cat,exp_cost",
    [
        ("SS 304 rate update 255", "SS 304", None, 255.0),
        ("copper cable cost 920 kar do", "XLPE Cu", "cable", 920.0),
        ("SS 316L price set 398.5", "SS 316L", None, 398.5),
        ("corrugated carton rate update 39", None, "packaging", 39.0),
    ],
)
def test_rate_update_command_parser(cmd: str, exp_grade: str | None, exp_cat: str | None, exp_cost: float):
    parsed = parse_rate_update_command(cmd)
    assert parsed is not None
    assert parsed["grade_match"] == exp_grade
    assert parsed["category_match"] == exp_cat
    assert parsed["new_cost_inr"] == pytest.approx(exp_cost)


def test_parser_performance_under_40ms(isolated_db: Path):
    # Warm read once then verify tight local deterministic budget
    parse_rfq_text("SS 304 pipe 2 inch Sch 40 500m Bhiwandi", db_path=isolated_db)
    t0 = time.perf_counter()
    for _ in range(10):
        parse_rfq_text("SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive", db_path=isolated_db)
    avg_ms = ((time.perf_counter() - t0) / 10.0) * 1000.0
    assert avg_ms < 40.0, f"Parser averaged {avg_ms:.2f}ms > 40ms NFR-002 cap"


def test_codemix_spoken_number_words_and_devanagari(isolated_db: Path):
    res = parse_rfq_text(
        "SS 304 pipe 1 inch schedule 40, 100 and 20 meter + four pieces SS 304 two inch flange Chakan, 15% discount de do",
        db_path=isolated_db,
    )
    assert res.buyer_city == "Chakan"
    assert len(res.clauses) == 2
    assert "PIPE-SS304-ERW-25NB-SCH40" in res.clauses[0].sku["sku_code"]
    assert res.clauses[0].requested_qty == pytest.approx(120.0)
    assert res.clauses[0].requested_unit == "meter"
    assert "FIT-SS304-SOF-50NB" in res.clauses[1].sku["sku_code"]
    assert res.clauses[1].requested_qty == pytest.approx(4.0)

    dev = parse_rfq_text("ढाई टन SS 304 3 इंच Sch 40 पाइप मनसीरो भेजो", db_path=isolated_db)
    assert dev.buyer_city == "Manesar"
    assert len(dev.clauses) == 1
    assert "PIPE-SS304-ERW-80NB-SCH40" in dev.clauses[0].sku["sku_code"]
    assert dev.clauses[0].requested_qty == pytest.approx(2.5)
    assert dev.clauses[0].requested_unit == "ton"

    # Regression: comma between quantity/grade and size/schedule must NOT split into two SKUs
    comma_single = parse_rfq_text("2 ton SS 304, 3 inch SCH 40 pipe Manesar bhejo", db_path=isolated_db)
    assert comma_single.buyer_city == "Manesar"
    assert len(comma_single.clauses) == 1
    assert "PIPE-SS304-ERW-80NB-SCH40" in comma_single.clauses[0].sku["sku_code"]
    assert comma_single.clauses[0].requested_qty == pytest.approx(2.0)
    assert comma_single.clauses[0].requested_unit == "ton"

    # Regression: '150 m' following 'SCH 80,' & comma after 'nahi' with 'Chakna'/'chakana'/'dbhiwandi'/'litre' ASR drift
    spoken = parse_rfq_text(
        "304 seamless pipe, 1 inch SCH 80, 150 m + 25 piece 1 inch SS, 304 elbow, peenya nahi, Chakna bhejo, GST inclusive.",
        db_path=isolated_db,
    )
    assert spoken.buyer_city == "Chakan"
    assert spoken.gst_mode == "inclusive"
    assert len(spoken.clauses) == 2
    assert "PIPE-SS304-SMLS-25NB-SCH80" in spoken.clauses[0].sku["sku_code"]
    assert spoken.clauses[0].requested_qty == pytest.approx(150.0)
    assert spoken.clauses[0].requested_unit == "meter"
    assert "FIT-SS304-ELB-25NB" in spoken.clauses[1].sku["sku_code"]
    assert spoken.clauses[1].requested_qty == pytest.approx(25.0)
    assert spoken.clauses[1].requested_unit == "pcs"

    video_retry = parse_rfq_text(
        "SS 304 seamless pipe 1 inch SCH 40 150 litre and 25 pieces 1 inch SS 304 elbow dbhiwandi nahi chakana bhejo GST inclusive.",
        db_path=isolated_db,
    )
    assert video_retry.buyer_city == "Chakan"
    assert video_retry.gst_mode == "inclusive"
    assert len(video_retry.clauses) == 2
    assert "PIPE-SS304-SMLS-25NB-SCH40" in video_retry.clauses[0].sku["sku_code"]
    assert video_retry.clauses[0].requested_qty == pytest.approx(150.0)
    assert video_retry.clauses[0].requested_unit == "meter"
    assert "FIT-SS304-ELB-25NB" in video_retry.clauses[1].sku["sku_code"]
    assert video_retry.clauses[1].requested_qty == pytest.approx(25.0)
