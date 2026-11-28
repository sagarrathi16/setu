"""Strict Cost & Margin Vault Privacy Serializer Audit — Zero leakage into Buyer outputs."""

from __future__ import annotations

import json
from pathlib import Path

from backend.quote_engine import (
    build_whatsapp_quote_text,
    evaluate_rfq,
    render_formal_quotation_html,
    render_tally_csv,
)


FORBIDDEN_KEYS = (
    "factory_cost_inr",
    "supplier_vendor",
    "margin_pct",
    "floor_margin_pct",
    "rate_age_days",
    "line_cost_inr",
    "total_cost_inr",
    "net_profit_inr",
    "total_profit_inr",
    "blended_margin_pct",
)

FORBIDDEN_STRINGS = (
    "Jindal Stainless Hisar",
    "Polycab Halol Plant",
    "Chaudhary Forge Chakan",
    "Ratnamani Metals",
)


def test_zero_private_cost_or_vendor_leak_across_all_buyer_outputs(isolated_db: Path):
    ev = evaluate_rfq(
        "SS 304 pipe chahiye 2 inch Sch 40, 800 meter, Bhiwandi delivery, 18% GST extra + "
        "20 pcs SS 304 2 inch Flange",
        buyer_name="Confidential Buyer Pvt Ltd",
        db_path=isolated_db,
    )

    # Confirm private vault fields ARE populated on desk_private
    assert ev.desk_private.total_cost_inr > 0
    assert ev.desk_private.lines[0].factory_cost_inr == 248.0
    assert "Jindal Stainless Hisar" in ev.desk_private.lines[0].supplier_vendor

    # Check 1: Buyer JSON string
    buyer_json_str = ev.buyer_public.model_dump_json()
    for fk in FORBIDDEN_KEYS:
        assert fk not in buyer_json_str, f"Leaked field '{fk}' inside BuyerQuotePublic JSON!"
    for fs in FORBIDDEN_STRINGS:
        assert fs not in buyer_json_str, f"Leaked supplier string '{fs}' inside BuyerQuotePublic JSON!"
    assert "248.0" not in buyer_json_str

    # Check 2: WhatsApp wa.me slip
    wa_text = build_whatsapp_quote_text(ev.buyer_public)
    for term in (*FORBIDDEN_KEYS, *FORBIDDEN_STRINGS, "Margin", "Floor Margin", "Factory Cost"):
        assert term not in wa_text, f"Leaked '{term}' inside WhatsApp buyer text!"

    # Check 3: Printable Formal Quotation HTML
    html_doc = render_formal_quotation_html(ev.buyer_public)
    for term in (*FORBIDDEN_KEYS, *FORBIDDEN_STRINGS, "Factory Cost", "Floor Margin"):
        assert term not in html_doc, f"Leaked '{term}' inside Formal Quotation HTML!"

    # Check 4: Tally CSV export
    csv_txt = render_tally_csv(ev.buyer_public)
    for term in (*FORBIDDEN_KEYS, *FORBIDDEN_STRINGS):
        assert term not in csv_txt, f"Leaked '{term}' inside Tally CSV!"

    # Sanity parse JSON keys explicitly
    buyer_dict = json.loads(buyer_json_str)
    for ln in buyer_dict["lines"]:
        assert set(ln.keys()) == {
            "sku_code", "name", "grade_or_spec", "size_label", "hsn_code",
            "qty_display", "unit_price_inr", "taxable_amount_inr",
            "gst_rate", "gst_amount_inr", "line_total_inr",
        }
