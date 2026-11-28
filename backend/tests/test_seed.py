"""Verify deterministic 160-SKU seed, ASTM A312 constants, HSN/GST slabs, & stale rates."""

from __future__ import annotations

from pathlib import Path
from backend.db import get_all_hubs, get_all_skus, list_skus


def test_seed_counts_and_hubs(isolated_db: Path):
    skus = get_all_skus(isolated_db)
    hubs = get_all_hubs(isolated_db)
    assert len(skus) == 160
    assert len(hubs) == 10

    categories = {s["category"]: 0 for s in skus}
    for s in skus:
        categories[s["category"]] += 1
    assert categories == {"pipe": 84, "fitting": 32, "cable": 28, "packaging": 16}


def test_verified_astm_pipe_weights_and_hsn(isolated_db: Path):
    skus = {s["sku_code"]: s for s in get_all_skus(isolated_db)}
    assert skus["PIPE-SS304-ERW-50NB-SCH40"]["kg_per_meter"] == 5.44
    assert skus["PIPE-SS304-ERW-50NB-SCH80"]["kg_per_meter"] == 7.48
    assert skus["PIPE-SS304-ERW-25NB-SCH40"]["kg_per_meter"] == 2.50
    assert skus["PIPE-SS304-ERW-80NB-SCH40"]["kg_per_meter"] == 10.25
    assert skus["PIPE-SS304-ERW-50NB-SCH40"]["hsn_code"] == "7306"
    assert skus["PIPE-SS304-SMLS-50NB-SCH40"]["hsn_code"] == "7304"

    # HSN 4819 corrugated cartons carry authentic 5% GST slab
    cartons = [s for s in skus.values() if s["category"] == "packaging"]
    assert all(c["hsn_code"] == "4819" and c["gst_rate"] == 5.0 for c in cartons)


def test_seeded_stale_commodity_rates(isolated_db: Path):
    skus = get_all_skus(isolated_db)
    cu_cables = [s for s in skus if "XLPE Cu" in s["grade_or_spec"]]
    assert len(cu_cables) == 21
    assert all(c["stale_flag"] and c["rate_age_days"] > 7 for c in cu_cables)

    ss304_erw_50 = [s for s in skus if s["sku_code"] == "PIPE-SS304-ERW-50NB-SCH40"][0]
    assert not ss304_erw_50["stale_flag"]


def test_fts5_search_works(isolated_db: Path):
    hits = list_skus(query="304 sch40 50nb", db_path=isolated_db)
    assert hits
    assert hits[0]["grade_or_spec"].startswith("SS 304")
