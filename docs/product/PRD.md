# Product Requirements Document (PRD): `BhaavBol` — Voice-First B2B RFQ-to-Quote Desk

**Event:** India Runs on Voice | A Scaler × Wispr Flow Hackathon (`https://hackos.scaler.com/wispr/`)  
**Product:** **`BhaavBol`** *(Speed-to-Quote Engineering Parser, Supplier-Owned Cost Vault & Margin Guard for IndiaMART / TradeIndia Suppliers)*  
**Round 2 Form:** Basis: **`A new idea`** · Theme: **`Livelihoods and small business`** · Deadline: **`2026-11-30 23:59 IST`**  
**Mandates Enforced:** HackOS Build Requirements + **Overrides 1–9** + **`RT-01`–`RT-12`**

---

## 1. Plain-English One-Liner, Target ICP & Anti-Cliché Positioning

### 1.1 One-Liner
**`BhaavBol`** lets Indian SME manufacturers and industrial wholesalers convert messy spoken or pasted Hinglish IndiaMART/WhatsApp RFQs (*"SS 304 pipe 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive"*) into verified weights (`4,352 kg`), freight, HSN/GST slabs, and margin-safe buyer quotations in **under 15 seconds** — strictly protecting internal factory costs and weekly volatile commodity floors (`AMBER_MARGIN_GUARD`).

### 1.2 Target Customer (`ICP`) & Validated Reality
- **Primary User (`Boutique Sales Desk`, `2–10` Inside-Sales Reps + Sales Coordinator):** Windows-PC-based inside sales desks at stainless/mild steel pipe traders, electrical cable stockists, flange/fitting fabricators, and corrugated box suppliers across industrial hubs (`Bhiwandi`, `Chakan`, `Peenya`, `Taloja`, `Vapi`, `Faridabad`, `Manesar`, `Morbi`, `Coimbatore`).
- **Existing Spend:** `200,000+` SME suppliers already pay **`₹30,000–₹3,00,000/year`** to IndiaMART / TradeIndia for BuyLeads (`₹50,000–₹10,00,000` order tickets) and use **IndiaMART Lead Manager + Excel Rate Sheets + WhatsApp Web + Tally Prime** simultaneously on desktop.
- **Commercial Urgency:** Broadcast BuyLeads reward the **first 1–2 suppliers** replying within **1–5 minutes** with substantiated specs (unit weights, `6m` mill lengths, Mill-to-Site transport, HSN/GST clarity). Manual Excel hunting costs `15–30` minutes and bleeds deals or quotes stale metal rates.

### 1.3 Anti-Cliché Separation (`G3`)
| Cliché / Neighbor Rejected | Why Judges Reject It | Structural Difference in `BhaavBol` |
|---|---|---|
| **Kirana *Udhaar* / Billing (`KhataVoice` / `VoiceKhata`)** | Post-sale retail *khata* is crowded on Play Store (`100k+`) and printed on the hackathon homepage; fails VC WTP scrutiny. | Pre-order industrial quotation (`QUO-*`) solving `kg ↔ meter` ASTM math and volatile factory cost staleness — **never** post-sale retail invoices/ledgers. |
| **IndiaMART WhatsApp Auto-Reply Chatbots (`BotReply / TailorTalk / AiSensy`)** | Send scripted chat greetings (*"share specs"*) or ₹4/min robo-calls; cannot access private volatile cost sheets because factories distrust cloud uploads. | Supplier-owned **local SQLite Cost Vault** executes real engineering math + blocks `>7d` stale steel/copper or below-floor quotes BEFORE dispatch, never uploading private margins to portals. |
| **Scooter-Mobile vs Desktop Conflict (`DealBot`)** | Field brokers ride scooters (Android Accessibility Wispr blocks Google Pay/BHIM UPI). | `100%` desktop-native inside sales workflow (`IndiaMART + Excel + WhatsApp Web` on Windows PC), making **Wispr Flow Desktop Pro + 100-term Dictionary + Command Mode** seamless. |

---

## 2. Functional Requirements (`FR-001`–`FR-010` — Strict 5-Flow Scope)

### `FR-001`: Zero-Key Auto-Seeded `SQLite FTS5` Private Cost Vault & Delivery Freight Matrix
- Container startup automatically creates and seeds **`~160` realistic Indian industrial SKUs** (`0` `.env`, `0` external Postgres/Redis, `0` manual CSV upload needed):
  - **Pipes (HSN `7304`/`7306`, `18%` GST):** SS `304`, `304L`, `316`, `316L` (ERW & Seamless) and MS `IS 1239` across `0.5"`, `1"`, `1.5"`, `2"`, `3"`, `4"` (`Sch 10 / 40 / 80`) carrying authentic `kg_per_meter` factors (`0.02491` / `0.02466` density basis), `std_pack_length = 6.0 m`, base `₹/kg` cost, and `₹/kg` list rates.
  - **Fittings & Flanges (HSN `7307`, `18%` GST):** Weld-neck, Slip-on, Blind (`SS 304/316`, `#150/#300` ASA) per-piece/weight pricing.
  - **Industrial Copper/Aluminium Cables (HSN `8544`, `18%` GST):** PVC/XLPE Armoured multi-core cables (`per meter` / `100m coil`), carrying deliberately seeded **`9–14 day stale` raw copper rates** alongside current SKUs for live `AMBER_MARGIN_GUARD` proof.
  - **Corrugated Cartons (HSN `4819`, `5%` GST):** Authentic **`5%`** slab per current Indian GST rules (proving non-hardcoded tax logic!).
  - **Delivery Freight Hubs (`10` industrial corridors):** `Ex-Works (₹0)`, `Bhiwandi`, `Taloja`, `Chakan`, `Peenya`, `Vapi`, `Faridabad`, `Manesar`, `Morbi`, `Coimbatore` carrying FTL `₹/kg` (`₹1.80–₹4.50/kg`), LTL surcharge (`+25%` under `500 kg`), and `min_freight_inr` (`₹1,200`).

### `FR-002`: Multi-Surface Desktop Ingestion (`Wispr Quote Bar` + `Paste Raw RFQ` + `3 Bundled WAVs` + `Guarded Mic`)
1. **Quote Command Bar (`<textarea>`):** Cursor-focused primary dictation surface built for **Wispr Flow Pro (`FLOW4SCALER`)** dictation and **Command Mode** inline rewrites.
2. **Paste Raw IndiaMART / WhatsApp RFQ Box:** Accepts multi-line chaotic BuyLead texts (`"Buyer req: 2in 304 pipe sch 40 800m Bhiwandi + 20 pcs 2in flange 304"`), extracting multiple line items cleanly in `< 20 ms`.
3. **3 Bundled Noisy Hinglish Industrial `.wav` RFQ Samples:** Self-hosted playable `.wav` clips triggered in 1 click so headless/remote graders without microphones hear authentic Hinglish industrial specs and watch full extraction live:
   - `rfq_ss304_bhiwandi.wav` (self-correction `500 nahi 800 meter`, Bhiwandi freight, `GST inclusive`)
   - `rfq_copper_stale_margin.wav` (triggers `STALE_COMMODITY_RATE` >7d on copper cable)
   - `rfq_flanges_moq_margin.wav` (multi-line pipe + flange + discount margin guard trigger)
4. **Guarded Live Mic Capture:** Strictly verifies `window.isSecureContext && navigator.mediaDevices?.getUserMedia && typeof AudioWorkletNode !== 'undefined'`. On insecure remote HTTP grading origins (`http://172.x.x.x:3000`), gracefully disables mic button cleanly without JS console errors and spotlights Text/Wispr Bar, Raw RFQ Paste, and bundled `.wav` replay. When allowed (`localhost` / HTTPS), downsamples native hardware `Float32Array` (`44.1/48 kHz`) explicitly to `16 kHz mono Int16 PCM` (`0` usage of `Web Speech API`).

### `FR-003`: Deterministic Hinglish Spec Parser & Engineering Math Engine (`>= 25` Pytest Cases)
Works **100% locally with zero LLM keys**:
- **Self-Correction State Reducer:** Handles `nahi`, `cancel`, `change to`, `make it`, `actually` across quantities, schedules, alloy grades, delivery cities, and GST mode (`"500 meter nahi 800 meter"`, `"Sch 40 nahi Sch 80"`, `"316 nahi 304"`, `"GST extra nahi inclusive"`).
- **Indian Numerals & Quantity Normalizer:** Handles `hazar`/`k`, `lakh`/`L`, `ton`/`MT` (`1000 kg`), Hindi word numbers (`ek, do, teen, paanch, das, bees, pachas, sau`), `pcs`/`nos`, `lengths` (`× 6.0 m`), `coil` (`× 100 m`), `meter`, `kg`.
- **Engineering Pipe Weight Conversion (`kg ↔ meter`):** Automatically computes `weight_kg = qty_m * sku.kg_per_meter` (or `qty_m = qty_kg / sku.kg_per_meter`) and mill-length bundling (`ceil(qty_m / 6.0)` pieces with `+Xm` trim variance note).
- **GST Extra vs Inclusive Mode:** If `"GST inclusive"` / `"incl"`, treats entered target rate or total carefully without double-applying tax (`taxable = gross / (1 + gst_rate)`).

### `FR-004`: Live Voice & Paste Cost Sheet Updates
Allows inside-sales coordinators to update volatile private factory cost rates cleanly without leaving the Quote Desk:
- **Spoken / Typed Rate Command:** `"SS 304 cost 255 kar do"`, `"Copper armoured rate 920 update"`, or inline quick edit updates `factory_cost_inr`, auto-recomputes `list_price_inr` (preserving target margin if set or keeping list rate), and resets `rate_updated_at` to `NOW` (`rate_age_days = 0`).

### `FR-005`: `AMBER_MARGIN_GUARD` Dispatch Lock (`HTTP 409 Conflict`)
Every evaluated quote checks three deterministic margin/compliance rules per line:
1. **`STALE_COMMODITY_RATE`:** `rate_age_days > 7` (flags commodity sheet older than 7 days — high alloy/copper price drift risk).
2. **`BELOW_FLOOR_MARGIN`:** Requested discount or negotiated buyer rate pushes `net_margin_pct < sku.floor_margin_pct`.
3. **`BELOW_MOQ`:** Line order qty is below `sku.moq` (`kg` / `pcs` / `coil`).
- **Hard Lock Behavior:** While any guard triggers, `guard_status = "AMBER_LOCKED"`, UI locks **`Copy wa.me Quote`** & **`Export Quotation`** controls, and **`POST /api/quotes/{quote_id}/dispatch` returns `HTTP 409`** until either resolved cleanly (1-tap **Refresh Rate**, bump to MOQ, reduce discount) OR explicitly confirmed with `{ "override_approved": true, "override_note": "..." }`.

### `FR-006`: Strict Dual-View Cost & Margin Vault Privacy Serializer (`pytest` Leak-Tested)
- **`DeskQuotePrivate` (Internal Only):** Contains `factory_cost_inr`, `supplier_vendor`, `margin_pct`, `floor_margin_pct`, `rate_age_days`, `total_cost_inr`, `net_profit_inr`.
- **`BuyerQuotePublic` (All External Outputs):** Whitelist Pydantic serializer that **physically excludes** every cost, vendor, and margin field before generating: (a) Buyer API JSON preview, (b) Downloadable/Printable Formal Quotation Card (`EST/QUO-*`), (c) Pre-filled **`wa.me` Quote Text**, and (d) Tally Quotation CSV/JSON.

### `FR-007`: Verified **`100`-Term** Industrial Wispr Dictionary Pack + ASR Comparison Proof
- One-click export of **exactly 100 verified Indian industrial & alloy terms** (`SS 304`, `SS 316L`, `IS 1239`, `ASTM A312`, `Schedule 40`, `Schedule 80`, `HSN 7306`, `HSN 7304`, `HSN 7307`, `HSN 8544`, `HSN 4819`, `Bhiwandi`, `Chakan`, `Peenya`, `Taloja`, `Ex-Works`, `MOQ`, `FTL`, `LTL`, `GST extra`, `GST inclusive`, etc.) formatted cleanly for Wispr Flow Desktop Dictionary import (`<= 60` chars/term).
- Interactive **`Generic ASR vs. Wispr Dictionary`** side-by-side comparison component demonstrating exact industrial spec accuracy lift vs mangled default speech recognition.

### `FR-008`: Single Multi-Stage Docker Boot (`:3000`) & Keyless Cloud Telemetry
- Single root `docker-compose.yml` builds React SPA inside Node container → mounts compiled static assets + `/api/*` directly on FastAPI `0.0.0.0:3000`.
- Boots 100% cleanly **with zero `.env` file and zero API keys**, displaying `"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"`.
- If `SARVAM_API_KEY` / `DEEPGRAM_API_KEY` / `GROQ_API_KEY` ARE supplied via env, audio endpoint routes along `Sarvam -> Deepgram -> Groq Whisper -> Local Deterministic Engine`.

---

## 3. Non-Functional Requirements (`NFR-001`–`NFR-007`)

| ID | Requirement | Measurable Acceptance Target |
|---|---|---|
| **`NFR-001`** | **Single-Command Docker Boot & Port** | `docker compose up --build` succeeds cleanly with zero `.env` and serves interactive `BhaavBol` HTML SPA at `http://localhost:3000/` (`HTTP 200`, `0` external CDN requests). |
| **`NFR-002`** | **Parsing & Quote Latency** | Deterministic RFQ parse + `SQLite FTS5` lookup + weight/GST/margin math completes in **`<= 40 ms` p95** locally. |
| **`NFR-003`** | **Zero Runtime Crashes on Remote HTTP** | Opening on insecure non-localhost HTTP (`http://172.x.x.x:3000`) emits **`0` uncaught JS console errors** when `navigator.mediaDevices` is `undefined`. |
| **`NFR-004`** | **Cost & Margin Vault Zero-Leak Guarantee** | **`0`** occurrences of `factory_cost_inr`, `supplier_vendor`, `margin_pct`, or `floor_margin_pct` in any Buyer API JSON, Quote Export HTML, or `wa.me` deep-link text. |
| **`NFR-005`** | **Self-Hosted Asset Integrity** | `0` runtime requests to external font CDNs, Tailwind CDNs, or remote ONNX/WASM CDNs. |
| **`NFR-006`** | **Parser Test Coverage** | Minimum **`>= 25` deterministic pytest cases** validating unseen Hinglish RFQs, self-corrections, units, GST modes, MOQ/staleness guards, rate updates, & privacy leaks. |
| **`NFR-007`** | **Honest B2B Unit Economics** | Documented uniformly everywhere: **`~₹250–₹400/rep/month`** blended ASR COGS (`~₹750–₹1,600/desk/month`) vs **`₹2,500–₹5,000/month`** per `3–5` rep desk = **`~65–75%` gross margin**. |

---

## 4. Acceptance Criteria (`AC-001`–`AC-016`)

| ID | Verification Criteria |
|---|---|
| **`AC-001`** | Clean container start (`docker compose up` with zero `.env` & empty DB volume) auto-seeds `~160` industrial SKUs across pipes, fittings, cables, and packaging + `10` freight hubs in `< 2.0s`. |
| **`AC-002`** | `GET /api/status` reports keyless deterministic mode cleanly (`"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"`) and lists the full `Sarvam -> Deepgram -> Groq -> Local` chain. |
| **`AC-003`** | Inputting *"SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive"* resolves strictly to `800 m` of `SS 304 2" Sch 40` (`5.44 kg/m` = `4,352.0 kg`, `134` lengths of `6m`, HSN `7306`), Bhiwandi freight, and mathematical inclusive GST back-calculation. |
| **`AC-004`** | Over **`>= 25` unseen Hinglish phrasing / edge-case tests** pass in `pytest` (`test_parser.py`). |
| **`AC-005`** | Quoting any SKU with `rate_age_days > 7` (e.g., seeded stale Copper Cable or SS 304 item) sets `guard_status = "AMBER_LOCKED"`, includes `STALE_COMMODITY_RATE`, locks dispatch UI, and returns `409 Conflict` from `POST /api/quotes/{id}/dispatch`. |
| **`AC-006`** | Applying an aggressive discount (`"15% discount de do"`) dropping margin below `floor_margin_pct` sets `BELOW_FLOOR_MARGIN` lock (`HTTP 409` until overridden or adjusted). |
| **`AC-007`** | Ordering below item `moq` triggers `BELOW_MOQ` in `AMBER_MARGIN_GUARD`. |
| **`AC-008`** | Executing voice/text rate command (`"SS 304 rate update 252"` or `POST /api/catalog/{id}/rate`) updates `factory_cost_inr`, resets `rate_age_days = 0`, and re-evaluation flips quote status to `GREEN_READY`. |
| **`AC-009`** | Passing `{ "override_approved": true }` unlocks dispatch cleanly with recorded audit log timestamp. |
| **`AC-010`** | `BuyerQuotePublic` JSON, printable Formal Quotation Card (`EST/QUO-*`), `wa.me` share text, and Tally CSV contain **zero** occurrences of factory cost, margin %, floor margin %, or supplier vendor name (`test_privacy.py`). |
| **`AC-011`** | Corrugated box (`HSN 4819`) applies `5%` GST while pipes/flanges/cables (`7304/7306/7307/8544`) apply `18%` GST accurately. |
| **`AC-012`** | Pasting multi-line raw IndiaMART / WhatsApp inquiry text extracts multiple items into one unified quote. |
| **`AC-013`** | Exporting `GET /api/wispr/dictionary.json` returns **exactly `100` unique verified terms** (`<= 60` chars each) + snippets ready for Wispr Desktop import. |
| **`AC-014`** | All 3 bundled `.wav` RFQ clips play cleanly in browser UI and populate live extracted quotes with zero API keys. |
| **`AC-015`** | `window.isSecureContext === false` simulation (Playwright on non-localhost HTTP / mocked `mediaDevices: undefined`) renders full UI with `0` console errors and graceful fallback notice. |
| **`AC-016`** | Built bundle (`frontend/dist`) & `frontend/index.html` pass `grep` check showing `0` external CDN links (`fonts.googleapis`, `cdn.jsdelivr`, `unpkg`) and `0` `SpeechRecognition` calls. |

---

## 5. Data Honesty Classification (`REAL` vs `KEYLESS_DETERMINISTIC` vs `OPTIONAL_CLOUD`) & Explicit Non-Goals

| Component | Classification | Exact Runtime Behavior |
|---|---|---|
| **`SQLite FTS5` Cost Vault & Freight Hubs** | **`REAL`** | Live SQLite WAL + FTS5 DB persisted in container/local file; mutates cleanly on rate updates, dispatches, & overrides. |
| **Engineering Pipe Weight (`kg ↔ m`), GST (`extra`/`incl`) & `AMBER_MARGIN_GUARD`** | **`REAL`** | Pure deterministic ASTM A312 / IS 1239 / GST tax arithmetic verified across unit tests. |
| **Deterministic Hinglish Parser & Raw RFQ Extractor** | **`KEYLESS_DETERMINISTIC`** | Zero-key Python finite-state NLP/regex + FTS5 parser operating cleanly out of the box without LLM/ASR keys. |
| **Dual-View Cost/Margin Vault Masking (`DeskPrivate` vs `BuyerPublic`)** | **`REAL`** | Strict Pydantic serialization boundary + leak tests. |
| **3 Bundled Noisy `.wav` RFQ Fixtures + Guarded `AudioWorkletNode`** | **`REAL`** | Real PCM WAV files played & decoded in browser; live mic records real `Float32 -> 16 kHz Int16 PCM` when `isSecureContext` allows. |
| **Wispr `100`-Term Dictionary + Generic ASR Comparison + Quote Command Bar** | **`REAL`** | Live cursor-ready `<textarea>` + downloadable JSON Pack for Wispr Desktop Pro (`FLOW4SCALER`) + live benchmark comparison. |
| **Cloud ASR (`Sarvam saaras:v4 -> Deepgram -> Groq Whisper`)** | **`OPTIONAL_CLOUD`** | Activates cleanly if keys exist in env; degrades gracefully without keys with explicit status badge. |

**Explicit Non-Goals (Override #8):** No multi-vertical retail/real-estate switchers, no `.ics` export, no `1,000`-term padded dictionaries, no live Meta WABA or IndiaMART Seller API keys, and no login/auth gates blocking `:3000`.
