"""Engineering math (ASTM weight, GST inclusive/extra, 5% carton) & AMBER_MARGIN_GUARD 409 lock tests."""

from __future__ import annotations

from pathlib import Path
import pytest

from backend.db import bulk_update_rate_by_filter
from backend.quote_engine import dispatch_quote, evaluate_rfq


def test_ss304_2in_sch40_weight_bundles_and_inclusive_gst(isolated_db: Path):
    ev = evaluate_rfq(
        "SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive",
        buyer_name="Apex Pharma",
        db_path=isolated_db,
    )
    assert ev.guard_status == "GREEN_READY"
    assert ev.guard_reasons == []

    line = ev.desk_private.lines[0]
    # 800m * 5.44 kg/m = 4,352.0 kg ; ceil(800/6) = 134 lengths
    assert line.effective_weight_kg == pytest.approx(4352.0)
    assert line.std_lengths_count == 134
    assert line.bundle_meters == pytest.approx(804.0)
    assert line.gst_rate == 18.0
    assert ev.desk_private.gst_mode == "inclusive"
    # Buyer unit price carries inclusive 18% GST while margin uses pre-GST taxable unit price
    assert line.applied_unit_price_inr > line.taxable_unit_price_inr
    expected_margin = round(((line.taxable_amount_inr - line.line_cost_inr) / line.taxable_amount_inr) * 100.0, 2)
    assert line.margin_pct == pytest.approx(expected_margin)


def test_corrugated_carton_uses_5_pct_gst(isolated_db: Path):
    ev = evaluate_rfq("5-Ply corrugated carton box 18x12x12, 500 pcs Ex-Works GST extra", db_path=isolated_db)
    assert ev.guard_status == "GREEN_READY"
    assert ev.desk_private.freight_inr == 0.0
    line = ev.desk_private.lines[0]
    assert line.hsn_code == "4819"
    assert line.gst_rate == 5.0
    assert line.gst_amount_inr == pytest.approx(round(line.taxable_amount_inr * 0.05, 2))


def test_stale_copper_rate_locks_dispatch_with_409_and_unlocks_on_refresh(isolated_db: Path):
    ev = evaluate_rfq("XLPE Copper Armoured 4 Core 25 sqmm cable 250 meter Peenya", db_path=isolated_db)
    assert ev.guard_status == "AMBER_LOCKED"
    codes = {r.code for r in ev.guard_reasons}
    assert "STALE_COMMODITY_RATE" in codes

    # Dispatch blocked with HTTP 409
    status_code, payload = dispatch_quote(ev.quote_id, override_approved=False, db_path=isolated_db)
    assert status_code == 409
    assert payload["error"] == "AMBER_MARGIN_GUARD_LOCKED"

    # Refresh Copper Cable rate -> rate_age_days resets to 0 -> re-evaluate unlocks cleanly
    updated = bulk_update_rate_by_filter("XLPE Cu", "cable", 815.0, db_path=isolated_db)
    assert len(updated) == 21
    ev2 = evaluate_rfq("XLPE Copper Armoured 4 Core 25 sqmm cable 250 meter Peenya", db_path=isolated_db)
    assert ev2.guard_status == "GREEN_READY"
    ok_code, ok_resp = dispatch_quote(ev2.quote_id, override_approved=False, db_path=isolated_db)
    assert ok_code == 200
    assert ok_resp.dispatched is True  # type: ignore[union-attr]


def test_moq_and_margin_breach_and_override_unlock(isolated_db: Path):
    ev = evaluate_rfq(
        "SS 304 pipe 1 inch Sch 40 120 meter + 4 pcs SS 304 2 inch Flange Chakan, 15% discount de do",
        db_path=isolated_db,
    )
    assert ev.guard_status == "AMBER_LOCKED"
    codes = {r.code for r in ev.guard_reasons}
    assert "BELOW_MOQ" in codes
    assert "BELOW_FLOOR_MARGIN" in codes

    blocked_code, _ = dispatch_quote(ev.quote_id, override_approved=False, db_path=isolated_db)
    assert blocked_code == 409

    unlock_code, unlock_resp = dispatch_quote(
        ev.quote_id,
        override_approved=True,
        override_note="Founder approved strategic trial lot",
        db_path=isolated_db,
    )
    assert unlock_code == 200
    assert unlock_resp.override_approved is True  # type: ignore[union-attr]
