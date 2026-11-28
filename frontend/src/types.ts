export type ThemeMode = 'light' | 'dark';
export type DeskTab = 'quote' | 'vault' | 'wispr';
export type GuardStatus = 'GREEN_READY' | 'AMBER_LOCKED';
export type GstMode = 'extra' | 'inclusive';

export interface GuardReason {
  code: 'STALE_COMMODITY_RATE' | 'BELOW_FLOOR_MARGIN' | 'BELOW_MOQ';
  sku_code: string;
  detail: string;
}

export interface DeskLinePrivate {
  sku_id: number;
  sku_code: string;
  name: string;
  category: string;
  grade_or_spec: string;
  size_label: string;
  hsn_code: string;
  unit_base: string;
  requested_qty: number;
  requested_unit: string;
  effective_qty: number;
  effective_weight_kg: number;
  std_lengths_count: number | null;
  bundle_meters: number | null;
  kg_per_meter: number;
  moq: number;
  factory_cost_inr: number;
  supplier_vendor: string;
  rate_age_days: number;
  list_price_inr: number;
  applied_unit_price_inr: number;
  discount_pct: number;
  floor_margin_pct: number;
  taxable_unit_price_inr: number;
  taxable_amount_inr: number;
  gst_rate: number;
  gst_amount_inr: number;
  line_total_inr: number;
  line_cost_inr: number;
  margin_pct: number;
  net_profit_inr: number;
  matched_confidence: number;
}

export interface DeskQuotePrivate {
  quote_id: string;
  created_at: string;
  raw_input_text: string;
  normalized_clause_summary: string[];
  buyer_name: string;
  buyer_city: string;
  transit_days: string;
  gst_mode: GstMode;
  guard_status: GuardStatus;
  guard_reasons: GuardReason[];
  dispatched: boolean;
  override_approved: boolean;
  override_note: string | null;
  total_weight_kg: number;
  freight_inr: number;
  freight_gst_inr: number;
  freight_tier: string;
  total_taxable_inr: number;
  total_gst_inr: number;
  grand_total_inr: number;
  total_cost_inr: number;
  total_profit_inr: number;
  blended_margin_pct: number;
  parse_latency_ms: number;
  lines: DeskLinePrivate[];
}

export interface BuyerLinePublic {
  sku_code: string;
  name: string;
  grade_or_spec: string;
  size_label: string;
  hsn_code: string;
  qty_display: string;
  unit_price_inr: number;
  taxable_amount_inr: number;
  gst_rate: number;
  gst_amount_inr: number;
  line_total_inr: number;
}

export interface BuyerQuotePublic {
  quote_id: string;
  created_at: string;
  valid_until: string;
  buyer_name: string;
  buyer_city: string;
  transit_days: string;
  gst_mode: GstMode;
  total_weight_kg: number;
  freight_inr: number;
  freight_gst_inr: number;
  total_taxable_inr: number;
  total_gst_inr: number;
  grand_total_inr: number;
  lines: BuyerLinePublic[];
}

export interface EvaluateQuoteResponse {
  quote_id: string;
  guard_status: GuardStatus;
  guard_reasons: GuardReason[];
  desk_private: DeskQuotePrivate;
  buyer_public: BuyerQuotePublic;
}

export interface DispatchQuoteResponse {
  quote_id: string;
  dispatched: boolean;
  override_approved: boolean;
  guard_status: GuardStatus;
  whatsapp_text: string;
  wa_me_url: string;
  buyer_public: BuyerQuotePublic;
}

export interface CatalogSku {
  sku_id: number;
  sku_code: string;
  name: string;
  category: string;
  grade_or_spec: string;
  size_label: string;
  od_mm: number | null;
  wt_mm: number | null;
  kg_per_meter: number;
  std_pack_length: number;
  unit_base: string;
  hsn_code: string;
  gst_rate: number;
  factory_cost_inr: number;
  list_price_inr: number;
  floor_margin_pct: number;
  moq: number;
  supplier_vendor: string;
  rate_updated_at: string;
  rate_age_days: number;
  stale_flag: boolean;
  current_margin_pct: number;
}

export interface RuntimeStatus {
  service: string;
  status: string;
  sku_count: number;
  stale_sku_count: number;
  freight_hub_count: number;
  mode: 'local_deterministic' | 'cloud_assisted';
  badge_text: string;
  providers?: Record<string, { configured: boolean; model: string; cogs_per_min: string }>;
  fallback_chain: string[];
  unit_economics: {
    rep_monthly_cogs_inr: string;
    desk_monthly_cogs_inr: string;
    desk_saas_price_inr: string;
    blended_gross_margin: string;
  };
}

export interface WavFixture {
  id: string;
  filename: string;
  title: string;
  duration_label: string;
  transcript: string;
  expected_highlight: string;
}

export interface WisprPack {
  pack_name: string;
  version: string;
  target_surface: string;
  term_count: number;
  terms: Array<{ term: string; category: string; spoken_hint: string }>;
  command_snippets: Array<{ trigger: string; title: string; prompt: string }>;
  comparisons: Array<{
    id: string;
    scenario: string;
    spoken_hinglish: string;
    generic_asr: string;
    wispr_dictionary: string;
    spec_errors_generic: string[];
    accuracy_delta: string;
  }>;
}
