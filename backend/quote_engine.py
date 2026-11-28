"""Engineering unit math, GST extra/inclusive calculations, AMBER_MARGIN_GUARD & Buyer exports."""

from __future__ import annotations

import csv
import html
import io
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote as url_quote

from backend.db import (
    get_all_hubs,
    get_quote,
    next_quote_id,
    save_quote,
    update_quote_dispatch,
)
from backend.parser import ParsedRFQ, parse_rfq_text
from backend.schemas import (
    BuyerLinePublic,
    BuyerQuotePublic,
    DeskLinePrivate,
    DeskQuotePrivate,
    DispatchQuoteResponse,
    EvaluateQuoteResponse,
    GuardReason,
)


def _compute_effective_qty_and_weight(
    requested_qty: float,
    requested_unit: str,
    sku: dict[str, Any],
) -> tuple[float, float, int | None, float | None, str]:
    """Return (effective_qty_in_unit_base, weight_kg, std_lengths_count, bundle_meters, qty_display)."""
    unit_base = sku["unit_base"]
    kg_per_m = float(sku["kg_per_meter"] or 0.0)
    std_len = float(sku["std_pack_length"] or 1.0)

    if unit_base == "kg":
        if requested_unit == "meter" and kg_per_m > 0:
            weight_kg = round(requested_qty * kg_per_m, 2)
            lengths = int(math.ceil(requested_qty / std_len)) if std_len > 0 else None
            bundle_m = round(lengths * std_len, 2) if lengths else None
            disp = f"{requested_qty:g} m ({weight_kg:,.1f} kg · {lengths} × {std_len:g}m pipes)"
            return weight_kg, weight_kg, lengths, bundle_m, disp
        elif requested_unit == "length" and kg_per_m > 0:
            meters = round(requested_qty * std_len, 2)
            weight_kg = round(meters * kg_per_m, 2)
            lengths = int(math.ceil(requested_qty))
            disp = f"{meters:g} m ({weight_kg:,.1f} kg · {lengths} × {std_len:g}m pipes)"
            return weight_kg, weight_kg, lengths, meters, disp
        elif requested_unit == "ton":
            weight_kg = round(requested_qty * 1000.0, 2)
            approx_m = round(weight_kg / kg_per_m, 1) if kg_per_m > 0 else 0.0
            lengths = int(math.ceil(approx_m / std_len)) if (kg_per_m > 0 and std_len > 0) else None
            bundle_m = round(lengths * std_len, 2) if lengths else None
            disp = f"{weight_kg:,.1f} kg (~{approx_m:g} m · {lengths} × {std_len:g}m pipes)"
            return weight_kg, weight_kg, lengths, bundle_m, disp
        else:
            weight_kg = round(requested_qty, 2)
            approx_m = round(weight_kg / kg_per_m, 1) if kg_per_m > 0 else 0.0
            lengths = int(math.ceil(approx_m / std_len)) if (kg_per_m > 0 and std_len > 0) else None
            bundle_m = round(lengths * std_len, 2) if lengths else None
            disp = f"{weight_kg:,.1f} kg (~{approx_m:g} m · {lengths} × {std_len:g}m pipes)" if lengths else f"{weight_kg:,.1f} kg"
            return weight_kg, weight_kg, lengths, bundle_m, disp

    elif unit_base == "meter":
        if requested_unit == "coil":
            eff_m = round(requested_qty * std_len, 2)
        elif requested_unit == "length":
            eff_m = round(requested_qty * 6.0, 2)
        else:
            eff_m = round(requested_qty, 2)
        weight_kg = round(eff_m * max(kg_per_m, 0.5), 2)
        coils = int(math.ceil(eff_m / std_len)) if std_len > 0 else None
        disp = f"{eff_m:g} m ({coils} coil{'s' if coils != 1 else ''} std)" if coils else f"{eff_m:g} m"
        return eff_m, weight_kg, coils, eff_m, disp

    else:  # unit_base == "pcs"
        eff_pcs = round(requested_qty, 2)
        weight_kg = round(eff_pcs * max(kg_per_m, 0.5), 2)
        disp = f"{eff_pcs:g} pcs ({weight_kg:,.1f} kg est.)"
        return eff_pcs, weight_kg, None, None, disp


def _compute_freight(total_weight_kg: float, hub_name: str, db_path: Path | None = None) -> tuple[float, float, str]:
    hubs = {h["hub_name"]: h for h in get_all_hubs(db_path)}
    hub = hubs.get(hub_name) or hubs["Ex-Works"]
    if hub["hub_name"] == "Ex-Works" or total_weight_kg <= 0:
        return 0.0, 0.0, "Ex-Works Buyer Pickup (INR 0)"

    ftl = float(hub["ftl_rate_per_kg"])
    ltl_mult = float(hub["ltl_multiplier"])
    min_f = float(hub["min_freight_inr"])

    if total_weight_kg < 500.0:
        freight_inr = round(max(min_f, total_weight_kg * ftl * ltl_mult), 2)
        tier = f"LTL Part-Load ({hub['hub_name']} @ INR {ftl * ltl_mult:.2f}/kg, min INR {min_f:,.0f})"
    else:
        freight_inr = round(max(min_f, total_weight_kg * ftl), 2)
        tier = f"FTL Heavy Corridor ({hub['hub_name']} @ INR {ftl:.2f}/kg)"

    freight_gst = round(freight_inr * 0.18, 2)
    return freight_inr, freight_gst, tier


def evaluate_rfq(
    raw_text: str,
    buyer_name: str = "Prospective Buyer",
    db_path: Path | None = None,
) -> EvaluateQuoteResponse:
    """Run full Hinglish parse -> ASTM weight -> GST -> AMBER_MARGIN_GUARD -> persist."""
    import time

    t0 = time.perf_counter()
    parsed: ParsedRFQ = parse_rfq_text(raw_text, db_path=db_path)

    desk_lines: list[DeskLinePrivate] = []
    buyer_lines: list[BuyerLinePublic] = []
    guard_reasons: list[GuardReason] = []
    seen_guard_keys: set[tuple[str, str]] = set()

    total_weight_kg = 0.0
    total_taxable_material = 0.0
    total_material_gst = 0.0
    total_cost_inr = 0.0

    for clause in parsed.clauses:
        sku = clause.sku
        eff_qty, wt_kg, std_lengths, bundle_m, qty_display = _compute_effective_qty_and_weight(
            clause.requested_qty, clause.requested_unit, sku
        )
        total_weight_kg += wt_kg

        factory_cost = float(sku["factory_cost_inr"])
        list_px = float(sku["list_price_inr"])
        gst_rate = float(sku["gst_rate"])
        r = gst_rate / 100.0

        # Determine base unit selling rate prior to/under GST inclusive vs extra mode
        if clause.target_unit_price_inr is not None:
            quoted_unit_rate = float(clause.target_unit_price_inr)
            effective_disc = max(0.0, round(((list_px - quoted_unit_rate) / max(list_px, 1.0)) * 100.0, 2))
            if parsed.gst_mode == "inclusive":
                taxable_unit = round(quoted_unit_rate / (1.0 + r), 2)
                taxable_amount = round(eff_qty * taxable_unit, 2)
                gst_amount = round(eff_qty * quoted_unit_rate - taxable_amount, 2)
                public_unit = round(quoted_unit_rate, 2)
                line_total = round(taxable_amount + gst_amount, 2)
            else:
                taxable_unit = round(quoted_unit_rate, 2)
                taxable_amount = round(eff_qty * taxable_unit, 2)
                gst_amount = round(taxable_amount * r, 2)
                public_unit = taxable_unit
                line_total = round(taxable_amount + gst_amount, 2)
        else:
            effective_disc = round(clause.discount_pct, 2)
            discounted_ex_gst = round(list_px * (1.0 - effective_disc / 100.0), 2)
            taxable_unit = discounted_ex_gst
            taxable_amount = round(eff_qty * taxable_unit, 2)
            gst_amount = round(taxable_amount * r, 2)
            if parsed.gst_mode == "inclusive":
                # Gross buyer-visible rate includes GST slab cleanly; internal cost math stays pre-GST!
                public_unit = round(taxable_unit * (1.0 + r), 2)
                line_total = round(eff_qty * public_unit, 2)
                gst_amount = round(line_total - taxable_amount, 2)
            else:
                public_unit = taxable_unit
                line_total = round(taxable_amount + gst_amount, 2)

        line_cost = round(eff_qty * factory_cost, 2)
        net_profit = round(taxable_amount - line_cost, 2)
        margin_pct = round(((taxable_amount - line_cost) / taxable_amount) * 100.0, 2) if taxable_amount > 0 else -100.0

        total_taxable_material += taxable_amount
        total_material_gst += gst_amount
        total_cost_inr += line_cost

        # AMBER_MARGIN_GUARD checks (3 triggers)
        age = int(sku["rate_age_days"])
        if age > 7 and ("STALE_COMMODITY_RATE", sku["sku_code"]) not in seen_guard_keys:
            seen_guard_keys.add(("STALE_COMMODITY_RATE", sku["sku_code"]))
            guard_reasons.append(
                GuardReason(
                    code="STALE_COMMODITY_RATE",
                    sku_code=sku["sku_code"],
                    detail=f"{sku['grade_or_spec']} rate is {age}d old (>7d volatile metal threshold)",
                )
            )
        if margin_pct < float(sku["floor_margin_pct"]) and ("BELOW_FLOOR_MARGIN", sku["sku_code"]) not in seen_guard_keys:
            seen_guard_keys.add(("BELOW_FLOOR_MARGIN", sku["sku_code"]))
            guard_reasons.append(
                GuardReason(
                    code="BELOW_FLOOR_MARGIN",
                    sku_code=sku["sku_code"],
                    detail=f"Pre-GST margin {margin_pct:.1f}% is below floor {sku['floor_margin_pct']:.1f}%",
                )
            )
        if eff_qty < float(sku["moq"]) and ("BELOW_MOQ", sku["sku_code"]) not in seen_guard_keys:
            seen_guard_keys.add(("BELOW_MOQ", sku["sku_code"]))
            guard_reasons.append(
                GuardReason(
                    code="BELOW_MOQ",
                    sku_code=sku["sku_code"],
                    detail=f"Requested {eff_qty:g} {sku['unit_base']} is below MOQ {sku['moq']:g} {sku['unit_base']}",
                )
            )

        desk_lines.append(
            DeskLinePrivate(
                sku_id=sku["sku_id"],
                sku_code=sku["sku_code"],
                name=sku["name"],
                category=sku["category"],
                grade_or_spec=sku["grade_or_spec"],
                size_label=sku["size_label"],
                hsn_code=sku["hsn_code"],
                unit_base=sku["unit_base"],
                requested_qty=clause.requested_qty,
                requested_unit=clause.requested_unit,
                effective_qty=eff_qty,
                effective_weight_kg=wt_kg,
                std_lengths_count=std_lengths,
                bundle_meters=bundle_m,
                kg_per_meter=float(sku["kg_per_meter"]),
                moq=float(sku["moq"]),
                factory_cost_inr=factory_cost,
                supplier_vendor=sku["supplier_vendor"],
                rate_age_days=age,
                list_price_inr=list_px,
                applied_unit_price_inr=public_unit,
                discount_pct=effective_disc,
                floor_margin_pct=float(sku["floor_margin_pct"]),
                taxable_unit_price_inr=taxable_unit,
                taxable_amount_inr=taxable_amount,
                gst_rate=gst_rate,
                gst_amount_inr=gst_amount,
                line_total_inr=line_total,
                line_cost_inr=line_cost,
                margin_pct=margin_pct,
                net_profit_inr=net_profit,
                matched_confidence=clause.matched_confidence,
            )
        )

        # Public whitelist line — factory_cost_inr / supplier_vendor / margin_pct PHYSICALLY ABSENT
        buyer_lines.append(
            BuyerLinePublic(
                sku_code=sku["sku_code"],
                name=sku["name"],
                grade_or_spec=sku["grade_or_spec"],
                size_label=sku["size_label"],
                hsn_code=sku["hsn_code"],
                qty_display=qty_display,
                unit_price_inr=public_unit,
                taxable_amount_inr=taxable_amount,
                gst_rate=gst_rate,
                gst_amount_inr=gst_amount,
                line_total_inr=line_total,
            )
        )

    total_weight_kg = round(total_weight_kg, 2)
    freight_inr, freight_gst, freight_tier = _compute_freight(total_weight_kg, parsed.buyer_city, db_path=db_path)

    total_taxable = round(total_taxable_material + freight_inr, 2)
    total_gst = round(total_material_gst + freight_gst, 2)
    grand_total = round(total_taxable + total_gst, 2)

    total_profit = round(total_taxable_material - total_cost_inr, 2)
    blended_margin = round((total_profit / total_taxable_material) * 100.0, 2) if total_taxable_material > 0 else 0.0

    guard_status = "AMBER_LOCKED" if guard_reasons else "GREEN_READY"
    created_dt = datetime.now(timezone.utc).replace(microsecond=0)
    created_iso = created_dt.isoformat()
    valid_until_iso = (created_dt + timedelta(hours=48)).isoformat()
    quote_id = next_quote_id(db_path=db_path)
    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    desk_quote = DeskQuotePrivate(
        quote_id=quote_id,
        created_at=created_iso,
        raw_input_text=raw_text,
        normalized_clause_summary=[c.normalized_clause for c in parsed.clauses],
        buyer_name=buyer_name,
        buyer_city=parsed.buyer_city,
        transit_days=parsed.transit_days,
        gst_mode=parsed.gst_mode,  # type: ignore[arg-type]
        guard_status=guard_status,  # type: ignore[arg-type]
        guard_reasons=guard_reasons,
        dispatched=False,
        override_approved=False,
        override_note=None,
        total_weight_kg=total_weight_kg,
        freight_inr=freight_inr,
        freight_gst_inr=freight_gst,
        freight_tier=freight_tier,
        total_taxable_inr=total_taxable,
        total_gst_inr=total_gst,
        grand_total_inr=grand_total,
        total_cost_inr=round(total_cost_inr, 2),
        total_profit_inr=total_profit,
        blended_margin_pct=blended_margin,
        parse_latency_ms=latency_ms,
        lines=desk_lines,
    )

    # Strictly serialize from BuyerQuotePublic schema so private vault fields cannot exist here
    buyer_quote = BuyerQuotePublic(
        quote_id=quote_id,
        created_at=created_iso,
        valid_until=valid_until_iso,
        buyer_name=buyer_name,
        buyer_city=parsed.buyer_city,
        transit_days=parsed.transit_days,
        gst_mode=parsed.gst_mode,  # type: ignore[arg-type]
        total_weight_kg=total_weight_kg,
        freight_inr=freight_inr,
        freight_gst_inr=freight_gst,
        total_taxable_inr=total_taxable,
        total_gst_inr=total_gst,
        grand_total_inr=grand_total,
        lines=buyer_lines,
    )

    save_quote(
        {
            "quote_id": quote_id,
            "created_at": created_iso,
            "raw_input_text": raw_text,
            "buyer_city": parsed.buyer_city,
            "gst_mode": parsed.gst_mode,
            "guard_status": guard_status,
            "guard_reasons_json": json.dumps([r.model_dump() for r in guard_reasons]),
            "dispatched": False,
            "override_approved": False,
            "override_note": None,
            "desk_payload_json": desk_quote.model_dump_json(),
            "buyer_payload_json": buyer_quote.model_dump_json(),
        },
        db_path=db_path,
    )

    return EvaluateQuoteResponse(
        quote_id=quote_id,
        guard_status=guard_status,  # type: ignore[arg-type]
        guard_reasons=guard_reasons,
        desk_private=desk_quote,
        buyer_public=buyer_quote,
    )


def build_whatsapp_quote_text(buyer_quote: BuyerQuotePublic) -> str:
    """Render buyer-safe commercial quotation message exclusively from BuyerQuotePublic."""
    lines_txt = []
    for idx, ln in enumerate(buyer_quote.lines, start=1):
        lines_txt.append(
            f"{idx}. {ln.name} ({ln.grade_or_spec} · HSN {ln.hsn_code})\n"
            f"   Qty: {ln.qty_display}\n"
            f"   Rate ({'Incl.' if buyer_quote.gst_mode == 'inclusive' else 'Excl.'} {ln.gst_rate:g}% GST): INR {ln.unit_price_inr:,.2f} · Line Total: INR {ln.line_total_inr:,.2f}"
        )
    freight_line = (
        f"Freight ({buyer_quote.buyer_city}, {buyer_quote.transit_days}): INR {buyer_quote.freight_inr:,.2f} + GST INR {buyer_quote.freight_gst_inr:,.2f}"
        if buyer_quote.freight_inr > 0
        else f"Delivery Terms: {buyer_quote.buyer_city} ({buyer_quote.transit_days})"
    )
    return (
        f"*COMMERCIAL QUOTATION · {buyer_quote.quote_id}*\n"
        f"Attn: {buyer_quote.buyer_name}\n\n"
        + "\n".join(lines_txt)
        + f"\n\nEst. Dispatch Weight: {buyer_quote.total_weight_kg:,.1f} kg\n"
        + f"{freight_line}\n"
        + f"Taxable Value: INR {buyer_quote.total_taxable_inr:,.2f}\n"
        + f"Total GST: INR {buyer_quote.total_gst_inr:,.2f}\n"
        + f"*Grand Total: INR {buyer_quote.grand_total_inr:,.2f}*\n"
        + "Valid for 48 hrs · Subject to prior sale."
    )


def dispatch_quote(
    quote_id: str,
    override_approved: bool = False,
    override_note: str = "",
    db_path: Path | None = None,
) -> tuple[int, DispatchQuoteResponse | dict[str, Any]]:
    """Enforce AMBER_MARGIN_GUARD HTTP 409 lock before emitting buyer dispatch payloads."""
    rec = get_quote(quote_id, db_path=db_path)
    if not rec:
        return 404, {"error": f"Quote {quote_id} not found"}

    guard_status = rec["guard_status"]
    reasons = json.loads(rec["guard_reasons_json"])

    if guard_status == "AMBER_LOCKED" and not override_approved:
        return 409, {
            "error": "AMBER_MARGIN_GUARD_LOCKED",
            "message": "Quote blocked from buyer dispatch until stale/margin/MOQ guard is resolved or explicitly overridden.",
            "guard_reasons": reasons,
        }

    buyer_quote = BuyerQuotePublic.model_validate_json(rec["buyer_payload_json"])
    desk_quote = DeskQuotePrivate.model_validate_json(rec["desk_payload_json"])
    desk_quote.dispatched = True
    desk_quote.override_approved = bool(override_approved or rec["override_approved"])
    if override_note:
        desk_quote.override_note = override_note

    update_quote_dispatch(
        quote_id=quote_id,
        dispatched=True,
        override_approved=desk_quote.override_approved,
        override_note=desk_quote.override_note,
        desk_payload_json=desk_quote.model_dump_json(),
        db_path=db_path,
    )

    wa_text = build_whatsapp_quote_text(buyer_quote)
    wa_url = f"https://wa.me/?text={url_quote(wa_text)}"

    return 200, DispatchQuoteResponse(
        quote_id=quote_id,
        dispatched=True,
        override_approved=desk_quote.override_approved,
        guard_status=guard_status,
        whatsapp_text=wa_text,
        wa_me_url=wa_url,
        buyer_public=buyer_quote,
    )


def render_formal_quotation_html(buyer_quote: BuyerQuotePublic) -> str:
    """Render standalone printable Quotation Card strictly from BuyerQuotePublic (0 leaked fields)."""
    rows_html = []
    for idx, ln in enumerate(buyer_quote.lines, start=1):
        rows_html.append(
            f"<tr>"
            f"<td>{idx}</td>"
            f"<td><strong>{html.escape(ln.name)}</strong><br/><span class='sub'>{html.escape(ln.sku_code)} · {html.escape(ln.grade_or_spec)}</span></td>"
            f"<td class='num'>{html.escape(ln.hsn_code)}</td>"
            f"<td>{html.escape(ln.qty_display)}</td>"
            f"<td class='num'>INR {ln.unit_price_inr:,.2f}</td>"
            f"<td class='num'>{ln.gst_rate:g}%</td>"
            f"<td class='num'><strong>INR {ln.line_total_inr:,.2f}</strong></td>"
            f"</tr>"
        )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Formal Quotation {html.escape(buyer_quote.quote_id)}</title>
<style>
  body {{ font-family: 'Segoe UI', system-ui, sans-serif; color: #161d24; margin: 32px; background: #fff; }}
  .hdr {{ display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 2px solid #1d4ed8; padding-bottom: 16px; margin-bottom: 24px; }}
  h1 {{ margin: 0; font-size: 22px; color: #161d24; }}
  .meta {{ font-size: 13px; color: #4e5b68; line-height: 1.5; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 16px; font-variant-numeric: tabular-nums; }}
  th, td {{ padding: 10px 12px; border-bottom: 1px solid #d8e1ea; text-align: left; font-size: 13px; }}
  th {{ background: #f0f4f8; font-weight: 600; }}
  td.num, th.num {{ text-align: right; }}
  .sub {{ font-size: 11px; color: #4e5b68; }}
  .totals {{ margin-top: 24px; margin-left: auto; width: 320px; font-variant-numeric: tabular-nums; font-size: 14px; }}
  .tot-row {{ display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid #e1e7ee; }}
  .tot-grand {{ font-size: 17px; font-weight: 700; color: #1d4ed8; border-bottom: none; padding-top: 10px; }}
  .foot {{ margin-top: 32px; font-size: 12px; color: #4e5b68; border-top: 1px solid #e1e7ee; padding-top: 12px; }}
</style>
</head>
<body>
  <div class="hdr">
    <div>
      <h1>ESTIMATE / COMMERCIAL QUOTATION</h1>
      <div class="meta">Quote Ref: <strong>{html.escape(buyer_quote.quote_id)}</strong> · GST Mode: <strong>{html.escape(buyer_quote.gst_mode.upper())}</strong></div>
    </div>
    <div class="meta" style="text-align:right">
      <div>Buyer: <strong>{html.escape(buyer_quote.buyer_name)}</strong></div>
      <div>Destination: {html.escape(buyer_quote.buyer_city)} ({html.escape(buyer_quote.transit_days)})</div>
      <div>Est. Weight: {buyer_quote.total_weight_kg:,.1f} kg</div>
    </div>
  </div>
  <table>
    <thead>
      <tr>
        <th>#</th><th>Item Specification</th><th class="num">HSN</th><th>Qty &amp; Mill Bundle</th><th class="num">Unit Rate</th><th class="num">GST</th><th class="num">Line Total</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>
  <div class="totals">
    <div class="tot-row"><span>Freight ({html.escape(buyer_quote.buyer_city)})</span><span>INR {buyer_quote.freight_inr:,.2f}</span></div>
    <div class="tot-row"><span>Total Taxable Value</span><span>INR {buyer_quote.total_taxable_inr:,.2f}</span></div>
    <div class="tot-row"><span>Total GST</span><span>INR {buyer_quote.total_gst_inr:,.2f}</span></div>
    <div class="tot-row tot-grand"><span>Grand Total</span><span>INR {buyer_quote.grand_total_inr:,.2f}</span></div>
  </div>
  <div class="foot">Validity: 48 hours from issuance. Subject to standard trade &amp; delivery terms. Generated via BhaavBol Quote Desk.</div>
</body>
</html>"""


def render_tally_csv(buyer_quote: BuyerQuotePublic) -> str:
    """Export clean Tally-importable quotation CSV exclusively from BuyerQuotePublic."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "QuoteRef",
        "Date",
        "BuyerName",
        "DeliveryCity",
        "GSTMode",
        "SKUCode",
        "Description",
        "HSN",
        "QtySpecification",
        "BuyerUnitRateINR",
        "TaxableValueINR",
        "GSTRatePct",
        "GSTAmountINR",
        "LineTotalINR",
        "FreightINR",
        "GrandTotalINR",
    ])
    for ln in buyer_quote.lines:
        writer.writerow([
            buyer_quote.quote_id,
            buyer_quote.created_at[:10],
            buyer_quote.buyer_name,
            buyer_quote.buyer_city,
            buyer_quote.gst_mode,
            ln.sku_code,
            ln.name,
            ln.hsn_code,
            ln.qty_display,
            f"{ln.unit_price_inr:.2f}",
            f"{ln.taxable_amount_inr:.2f}",
            f"{ln.gst_rate:g}",
            f"{ln.gst_amount_inr:.2f}",
            f"{ln.line_total_inr:.2f}",
            f"{buyer_quote.freight_inr:.2f}",
            f"{buyer_quote.grand_total_inr:.2f}",
        ])
    return buf.getvalue()
