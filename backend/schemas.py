"""Pydantic v2 boundary contracts separating Desk Private Vault from Buyer Public outputs."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


GuardStatus = Literal["GREEN_READY", "AMBER_LOCKED"]
GstMode = Literal["extra", "inclusive"]


class GuardReason(BaseModel):
    code: Literal["STALE_COMMODITY_RATE", "BELOW_FLOOR_MARGIN", "BELOW_MOQ"]
    sku_code: str
    detail: str


class EvaluateQuoteRequest(BaseModel):
    raw_text: str = Field(min_length=2, max_length=4000)
    buyer_name: str = Field(default="Prospective Buyer", max_length=120)
    source_channel: Literal["wispr_bar", "whatsapp_paste", "indiamart_paste", "wav_fixture", "live_mic"] = "wispr_bar"


class DispatchQuoteRequest(BaseModel):
    override_approved: bool = False
    override_note: str = Field(default="", max_length=300)


class RateUpdateRequest(BaseModel):
    factory_cost_inr: float = Field(gt=0)
    list_price_inr: float | None = Field(default=None, gt=0)


class RateCommandRequest(BaseModel):
    command_text: str = Field(min_length=3, max_length=500)


# ---------------------------------------------------------------------------
# PRIVATE SALES DESK CONTRACT (Contains cost, vendor, floor & realized margins)
# ---------------------------------------------------------------------------

class DeskLinePrivate(BaseModel):
    sku_id: int
    sku_code: str
    name: str
    category: str
    grade_or_spec: str
    size_label: str
    hsn_code: str
    unit_base: str
    requested_qty: float
    requested_unit: str
    effective_qty: float
    effective_weight_kg: float
    std_lengths_count: int | None = None
    bundle_meters: float | None = None
    kg_per_meter: float
    moq: float
    factory_cost_inr: float
    supplier_vendor: str
    rate_age_days: int
    list_price_inr: float
    applied_unit_price_inr: float
    discount_pct: float
    floor_margin_pct: float
    taxable_unit_price_inr: float
    taxable_amount_inr: float
    gst_rate: float
    gst_amount_inr: float
    line_total_inr: float
    line_cost_inr: float
    margin_pct: float
    net_profit_inr: float
    matched_confidence: float


class DeskQuotePrivate(BaseModel):
    quote_id: str
    created_at: str
    raw_input_text: str
    normalized_clause_summary: list[str]
    buyer_name: str
    buyer_city: str
    transit_days: str
    gst_mode: GstMode
    guard_status: GuardStatus
    guard_reasons: list[GuardReason]
    dispatched: bool
    override_approved: bool
    override_note: str | None = None
    total_weight_kg: float
    freight_inr: float
    freight_gst_inr: float
    freight_tier: str
    total_taxable_inr: float
    total_gst_inr: float
    grand_total_inr: float
    total_cost_inr: float
    total_profit_inr: float
    blended_margin_pct: float
    parse_latency_ms: float
    lines: list[DeskLinePrivate]


# ---------------------------------------------------------------------------
# PUBLIC BUYER WHITELIST CONTRACT
# Zero factory_cost_inr, supplier_vendor, margin_pct, floor_margin_pct, rate_age_days
# ---------------------------------------------------------------------------

class BuyerLinePublic(BaseModel):
    sku_code: str
    name: str
    grade_or_spec: str
    size_label: str
    hsn_code: str
    qty_display: str
    unit_price_inr: float
    taxable_amount_inr: float
    gst_rate: float
    gst_amount_inr: float
    line_total_inr: float


class BuyerQuotePublic(BaseModel):
    quote_id: str
    created_at: str
    valid_until: str
    buyer_name: str
    buyer_city: str
    transit_days: str
    gst_mode: GstMode
    total_weight_kg: float
    freight_inr: float
    freight_gst_inr: float
    total_taxable_inr: float
    total_gst_inr: float
    grand_total_inr: float
    lines: list[BuyerLinePublic]


class EvaluateQuoteResponse(BaseModel):
    quote_id: str
    guard_status: GuardStatus
    guard_reasons: list[GuardReason]
    desk_private: DeskQuotePrivate
    buyer_public: BuyerQuotePublic


class DispatchQuoteResponse(BaseModel):
    quote_id: str
    dispatched: bool
    override_approved: bool
    guard_status: GuardStatus
    whatsapp_text: str
    wa_me_url: str
    buyer_public: BuyerQuotePublic


class CatalogSkuOut(BaseModel):
    sku_id: int
    sku_code: str
    name: str
    category: str
    grade_or_spec: str
    size_label: str
    od_mm: float | None = None
    wt_mm: float | None = None
    kg_per_meter: float
    std_pack_length: float
    unit_base: str
    hsn_code: str
    gst_rate: float
    factory_cost_inr: float
    list_price_inr: float
    floor_margin_pct: float
    moq: float
    supplier_vendor: str
    rate_updated_at: str
    rate_age_days: int
    stale_flag: bool
    current_margin_pct: float
