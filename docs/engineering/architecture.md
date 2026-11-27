# Technical Architecture: `BhaavBol` — Voice-First B2B RFQ-to-Quote Desk

**Target Repository:** `C:\Users\sagar\Projects\bhaavbol` *(root `docker-compose.yml` exposing `3000:3000`)*  
**Stack:** Single Multi-Stage Container (`Node 22` builds Vite/React SPA → `Python 3.12-slim` FastAPI + embedded `SQLite 3 WAL/FTS5` on `:3000`)  
**Enforced Baseline:** Live HackOS Round 2 Rules + **Overrides 1–9** + `RT-01`–`RT-12` + `FR-001`–`FR-008`

---

## 1. System Topology & Multi-Stage Docker Architecture

```mermaid
flowchart TB
    subgraph Container["Single Docker Container (ports: 3000:3000, Zero .env Required)"]
        subgraph UI["Self-Hosted React + Vite + TS SPA (/dist mounted at /)"]
            CMD_BAR["Wispr-Ready Quote Command Bar (<textarea>)"]
            PASTE["Raw IndiaMART / WhatsApp RFQ Paste"]
            WAVS["3 Bundled Hinglish Industrial .wav Players"]
            MIC["Guarded AudioWorklet (isSecureContext check -> 16 kHz Int16 PCM)"]
            DESK_VIEW["Sales Desk Private View (Cost, Vendor, Margin %, Rate Age, 409 Lock)"]
            BUYER_VIEW["Buyer Public Preview (Cost/Margin Stripped, Printable Quote, wa.me, Tally CSV)"]
            WISPR_TAB["Wispr 100-Term Pack Export + Generic ASR vs Dictionary Proof"]
        end

        subgraph API["FastAPI Backend (:3000/api/*)"]
            STATUS["GET /api/status (Keyless Detection + Fallback Chain Telemetry)"]
            PARSER["Deterministic Hinglish Spec Parser (Self-Corrections + Indian Units)"]
            FTS["SQLite 3 WAL + FTS5 Engine (~160 Industrial SKUs + 10 Freight Hubs)"]
            MATH["ASTM Pipe Weight Engine (kg<->m, 6m bundles) + GST Extra/Inclusive"]
            GUARD["AMBER_MARGIN_GUARD (>7d Stale Alloy, Floor Margin %, MOQ -> HTTP 409)"]
            MASK["Pydantic Boundary Serializer (DeskQuotePrivate vs BuyerQuotePublic)"]
            RATE_UP["Live Cost Vault Rate Refresh (POST /api/catalog/{id}/rate)"]
            ASR["ASR Router (Optional Keys Only: Sarvam -> Deepgram -> Groq -> Local)"]
        end
    end

    CMD_BAR & PASTE & WAVS -->|"POST /api/quotes/evaluate"| PARSER
    MIC -->|"POST /api/asr/transcribe (Key Optional)"| ASR
    ASR --> PARSER
    PARSER <--> FTS
    FTS --> MATH
    MATH --> GUARD
    GUARD -->|"Private Desk View"| DESK_VIEW
    GUARD -->|"PASS or Override -> MASK"| MASK
    MASK -->|"Zero Cost/Margin Leak"| BUYER_VIEW
    RATE_UP -->|"Reset rate_age_days=0"| FTS
```

### 1.1 Dockerfile & `docker-compose.yml` Contract (Override #1 & #2)
- **`docker-compose.yml` (at repo root):** Single service `bhaavbol` mapping **`ports: - "3000:3000"`**, persisting SQLite optionally in `/app/data` (or cleanly auto-seeding ephemeral volume on fresh boot), **`0` Postgres/Redis sidecars**, **`0` required `.env`**.
- **Clean Keyless Startup Sequence:**
  1. Uvicorn starts FastAPI (`backend/app.py`) on `0.0.0.0:3000`.
  2. `init_db()` initializes `SQLite 3 WAL` (`data/bhaavbol.db`) and seeds `160` SKUs + `10` freight hubs automatically if empty (`< 400 ms`).
  3. Root `/` and SPA routes serve self-hosted `frontend/dist/index.html` (`0` external CSS/font/JS CDNs).
  4. `GET /api/status` checks `os.getenv("SARVAM_API_KEY")`, `DEEPGRAM_API_KEY`, `GROQ_API_KEY`; when blank, returns `mode: "local_deterministic"` and UI badge `"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"`.

---

## 2. Exact SQLite 3 Schema (`DDL`) & Seed Structure

```sql
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS skus (
    sku_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    sku_code          TEXT NOT NULL UNIQUE,
    name              TEXT NOT NULL,
    category          TEXT NOT NULL CHECK (category IN ('pipe','fitting','cable','packaging')),
    grade_or_spec     TEXT NOT NULL,           -- e.g. 'SS 304', 'SS 316L', 'IS 1239 MS', 'XLPE Cu 4C'
    size_label        TEXT NOT NULL,           -- e.g. '2 inch Sch 40', '25 sqmm 4 Core', '18x12x12 5-Ply'
    od_mm             REAL,                    -- Outside Diameter mm (for pipes)
    wt_mm             REAL,                    -- Wall Thickness mm (for pipes)
    kg_per_meter      REAL NOT NULL DEFAULT 0, -- ASTM A312 / IS 1239 weight per meter
    std_pack_length   REAL NOT NULL DEFAULT 1, -- 6.0m for pipes, 100.0m for cable coils, 1.0 for pcs/boxes
    unit_base         TEXT NOT NULL CHECK (unit_base IN ('kg','meter','pcs','coil')),
    hsn_code          TEXT NOT NULL,           -- '7304','7306','7307','8544','4819'
    gst_rate          REAL NOT NULL,           -- 18.0 for pipes/fittings/cables; 5.0 for 4819 cartons
    factory_cost_inr  REAL NOT NULL,           -- PRIVATE: NEVER serialized in Buyer outputs
    list_price_inr    REAL NOT NULL,           -- Public base selling rate (per unit_base)
    floor_margin_pct  REAL NOT NULL,           -- PRIVATE: minimum safe gross margin % (e.g. 12.0)
    moq               REAL NOT NULL DEFAULT 1, -- Minimum Order Quantity in unit_base
    supplier_vendor   TEXT NOT NULL,           -- PRIVATE: Jindal / Ratnamani / Polycab / Local Mill
    rate_updated_at   TEXT NOT NULL,           -- ISO UTC timestamp (used to compute rate_age_days > 7 lock)
    search_aliases    TEXT NOT NULL DEFAULT '' -- 'ss304 50nb 2in seamless erw pipe'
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

CREATE TABLE IF NOT EXISTS freight_hubs (
    hub_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    hub_name          TEXT NOT NULL UNIQUE,    -- 'Bhiwandi', 'Chakan', 'Peenya', 'Ex-Works', etc.
    aliases           TEXT NOT NULL,           -- 'bhiwandi bhiwandi godown mumbai thane'
    ftl_rate_per_kg   REAL NOT NULL,           -- e.g. 2.20 INR/kg Bhiwandi->Chakan
    ltl_multiplier    REAL NOT NULL DEFAULT 1.25,
    min_freight_inr   REAL NOT NULL DEFAULT 1200.0,
    transit_days      TEXT NOT NULL            -- 'Next Day', '2-3 Days'
);

CREATE TABLE IF NOT EXISTS quotes (
    quote_id          TEXT PRIMARY KEY,        -- 'QUO-2026-0001'
    created_at        TEXT NOT NULL,
    raw_input_text    TEXT NOT NULL,
    buyer_city        TEXT NOT NULL,
    gst_mode          TEXT NOT NULL CHECK (gst_mode IN ('extra','inclusive')),
    guard_status      TEXT NOT NULL CHECK (guard_status IN ('GREEN_READY','AMBER_LOCKED')),
    guard_reasons_json TEXT NOT NULL,
    dispatched        INTEGER NOT NULL DEFAULT 0,
    override_approved INTEGER NOT NULL DEFAULT 0,
    override_note     TEXT,
    desk_payload_json TEXT NOT NULL,           -- Internal Vault Snapshot
    buyer_payload_json TEXT NOT NULL           -- Stripped Buyer-Safe Snapshot
);
```

---

## 3. Exact Engineering Math & Quote Pricing Engine (`quote_engine.py`)

### 3.1 Pipe Mass & Mill-Length Bundling Formulas
For stainless steel pipes (`SS 304 / 316`, ASTM A312):

$$\text{kg/m} = (\text{OD}_{\text{mm}} - \text{WT}_{\text{mm}}) \times \text{WT}_{\text{mm}} \times 0.02491$$

Stored explicitly per SKU alongside verified ASTM B36.19 values (`1" Sch 40 = 2.50 kg/m`, `2" Sch 40 = 5.44 kg/m`, `2" Sch 80 = 7.48 kg/m`, `3" Sch 40 = 10.25 kg/m`).
- When buyer specifies `meters` on a `per-kg` priced pipe (`unit_base == 'kg'`):
  - `effective_kg = requested_meters * sku.kg_per_meter`
  - `standard_lengths = math.ceil(requested_meters / sku.std_pack_length)` (with advisory `bundle_meters = standard_lengths * 6.0`)
  - `material_cost_inr = effective_kg * sku.factory_cost_inr` (internal only)
  - `material_sell_inr = effective_kg * applied_unit_price_inr`

### 3.2 Corridor Freight Calculation
Given total order mass $W_{\text{kg}}$ across lines and destination hub $H$:
- If `H.hub_name == 'Ex-Works'`: `freight_inr = 0.0`
- Else if $W_{\text{kg}} < 500$: `freight_inr = max(H.min_freight_inr, W_kg * H.ftl_rate_per_kg * H.ltl_multiplier)`
- Else (FTL bulk slab): `freight_inr = max(H.min_freight_inr, W_kg * H.ftl_rate_per_kg)`

### 3.3 `GST Extra` vs `GST Inclusive` Math (`RT-07`, `RT-08`)
- **`gst_mode == 'extra'`:**
  - `taxable_value = material_sell_inr + freight_inr`
  - `gst_amount = round(material_sell_inr * (sku.gst_rate / 100.0) + freight_inr * 0.18, 2)`
  - `grand_total = round(taxable_value + gst_amount, 2)`
- **`gst_mode == 'inclusive'`:**
  - Quote treats target selling gross rate as inclusive of item GST slab ($r = \text{sku.gst\_rate}/100$, e.g. `0.18` on `7306`, `0.05` on `4819`):
  - `taxable_material = round(gross_material / (1.0 + r), 2)`
  - `gst_material = round(gross_material - taxable_material, 2)`
  - **CRITICAL MARGIN GUARD MATH:** Margin % ALWAYS computes against **pre-GST net taxable revenue**, never inflated by GST collected for the government:
    $$\text{margin\_pct} = \frac{\text{taxable\_material} - \text{material\_cost\_inr}}{\text{taxable\_material}} \times 100$$

### 3.4 `AMBER_MARGIN_GUARD` Decision Rules (`HTTP 409 Lock`)
```python
guard_reasons = []
if rate_age_days > 7:
    guard_reasons.append({
        "code": "STALE_COMMODITY_RATE",
        "detail": f"{sku.grade_or_spec} factory rate is {rate_age_days}d old (>7d threshold)"
    })
if computed_margin_pct < sku.floor_margin_pct:
    guard_reasons.append({
        "code": "BELOW_FLOOR_MARGIN",
        "detail": f"Net margin {computed_margin_pct:.1f}% < floor {sku.floor_margin_pct:.1f}%"
    })
if effective_qty < sku.moq:
    guard_reasons.append({
        "code": "BELOW_MOQ",
        "detail": f"Order qty {effective_qty:.1f} {sku.unit_base} < MOQ {sku.moq:.1f}"
    })
```

---

## 4. Deterministic Hinglish Spec Parser Pipeline (`parser.py` — `>=25` Pytest Cases)

Executes deterministically with **zero LLM dependency (`< 10 ms`)**:
1. **Clause Splitter:** Splits multi-item RFQs (`+`, `,`, `;`, `aur`, `\n`) while keeping inline corrections (`nahi`, `cancel`, `replace`, `instead of`, `make it`) inside their owning item segment.
2. **Self-Correction Reducer:** Applies ordered corrections across every spec attribute independently:
   - Quantity corrections: `(\d+(?:\.\d+)?|\w+)\s*(meter|mtr|m|kg|ton|mt|pcs|nos|coil|box)?\s+(?:nahi|not|no|sorry|make it|actually)\s+(\d+(?:\.\d+)?)\s*(meter|mtr|m|kg|ton|mt|pcs|nos|coil|box)?` → keeps final quantity/unit.
   - Grade / Schedule / City / GST corrections: `316\s+nahi\s+304`, `sch(?:edule)?\s*40\s+nahi\s+sch(?:edule)?\s*80`, `extra\s+nahi\s+inclusive`.
3. **Indian Number Normalization:** Converts `k` (`×1,000`), `hazar`/`hazaar` (`×1,000`), `lakh`/`lac`/`L` (`×100,000`), `ton`/`mt` (`×1,000 kg`), Hindi digits/words (`ek`..`sau`, `dedh`, `dhai`), percentage discounts (`3% chhodo` / `5 percent discount`).
4. **Dimension & Schedule Normalization:** Maps `2"`, `2 in`, `2 inch`, `50mm`, `50nb` -> canonical `2 inch` token; `sch40`, `sch-40`, `schedule 40` -> `Sch 40`; cleans typos (`biwandi` / `bhivandi` -> `Bhiwandi`, `peenya` / `pinya` -> `Peenya`, `chakan` / `pune chakan` -> `Chakan`).
5. **FTS5 + Multi-Signal Ranking:** Queries `skus_fts` (`unicode61`) + normalized category/grade/size/HSN exact score boost to pick the right industrial SKU deterministically on completely unseen phrasings.
6. **Rate-Update Intent Path (`POST /api/catalog/rate-command`):** Detects manager phrases (`"SS 304 rate update 252"`, `"copper cost 910 kar do"`) and updates all matching grade rows atomically in SQLite, clearing stale locks cleanly.

---

## 5. REST API Contracts & Cost Vault Privacy Boundary (`schemas.py`)

### 5.1 Core Endpoints
| Method & Path | Purpose | Key Behavior |
|---|---|---|
| `GET /api/status` | Runtime keyless health telemetry | Returns `sku_count`, active ASR mode (`local_deterministic` / cloud), COGS benchmark model. |
| `GET /api/catalog` | Lists private vault SKUs (`?q=...`) | Exposes `rate_age_days`, `stale_flag`, `factory_cost_inr` for Sales Desk Vault tab. |
| `POST /api/catalog/{sku_id}/rate` | Update single SKU cost/list rate | Resets `rate_updated_at = UTC NOW` -> unlocks `STALE_COMMODITY_RATE`. |
| `POST /api/catalog/rate-command` | Spoken/text bulk rate update | Parses `"SS 304 cost 252 kar do"` -> updates matching grade SKUs. |
| `POST /api/quotes/evaluate` | Main Hinglish / Raw RFQ evaluator | Returns BOTH `desk_private` AND strictly masked `buyer_public` blocks. |
| `POST /api/quotes/{quote_id}/dispatch` | Safe dispatch gate | **`409 Conflict`** if `guard_status == 'AMBER_LOCKED'` and `!override_approved`; `200` returns masked `wa.me` link + Tally CSV payload. |
| `GET /api/quotes/{quote_id}/export/{fmt}` | Exports `html` (Formal Printable Quote) or `tally_csv` | Strictly renders from `BuyerQuotePublic` (`0` cost/margin fields). |
| `GET /api/wispr/dictionary.json` | Exports **exactly `100`** verified terms + Snippets + comparison samples | JSON ready for Wispr Desktop Pro import. |
| `POST /api/asr/transcribe` | Optional live mic WAV upload (`16 kHz Int16`) | Uses `Sarvam -> Deepgram -> Groq Whisper` when keys exist; returns clean `key_not_set` notice otherwise. |

### 5.2 Strict Serializer Isolation Proof (`DeskQuotePrivate` vs `BuyerQuotePublic`)
```python
class BuyerLinePublic(BaseModel):
    sku_code: str
    name: str
    grade_or_spec: str
    size_label: str
    hsn_code: str
    qty_display: str          # e.g. "800 m (4,352.0 kg / 134 x 6m mill pipes)"
    unit_price_inr: float     # Public selling rate ONLY
    line_total_inr: float
    gst_rate: float
    gst_amount_inr: float
    # STRICTLY OMITTED: factory_cost_inr, supplier_vendor, margin_pct, floor_margin_pct, rate_age_days
```

---

## 6. Browser Mic Safety & Self-Hosted Frontend Asset Spec

```mermaid
sequenceDiagram
    participant UI as Browser UI (:3000)
    participant Sec as Security Context Check
    participant Audio as AudioWorkletNode (Native 44.1/48 kHz Float32)
    participant API as FastAPI /api/asr & /api/quotes/evaluate

    UI->>Sec: Click Hold-to-Talk Mic
    alt !window.isSecureContext || !navigator.mediaDevices
        Sec-->>UI: Graceful Notice (Zero JS Error) -> Spotlight Wispr Bar / Paste / 3 .wav Clips
    else Secure Context (localhost or HTTPS)
        Sec->>Audio: AudioContext.resume() -> Capture Float32Array
        Audio->>Audio: Explicit Downsample Float32 -> 16 kHz Mono Int16 PCM WAV
        Audio->>API: POST /api/asr/transcribe (or Keyless Local Notice)
    end
```

- **Zero External Assets:** `frontend/index.html` and `frontend/src/` MUST contain **zero** Google Fonts URLs, zero jsDelivr/unpkg scripts, and zero CDN WASM downloads. All styling uses self-hosted modern system geometric/grotesk font stacks + crisp inline SVGs + local `WAV` imports bundled by Vite into `frontend/dist`.
- **Single-Host Audio Testability:** All 3 bundled `.wav` RFQ fixtures live inside Vite's local `/assets` or FastAPI `/api/fixtures/{name}.wav` so clicking **Play & Parse** works deterministically across Chrome, Edge, Firefox, headless Playwright, and `http://172.x.x.x:3000` Docker runners.
