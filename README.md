# BhaavBol — Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk

Built for **India Runs on Voice | Scaler × Wispr Flow Hackathon** *(Theme: **Livelihoods and small business**)*

**BhaavBol** turns messy spoken or pasted Hinglish IndiaMART / WhatsApp BuyLeads into weight-verified, freight-costed, HSN/GST-compliant commercial quotations in **under 15 seconds** — while keeping internal mill purchase costs, supplier vendors, and margin floors sealed inside a local SQLite Cost Vault.

---

## Quick Start (100% Keyless `docker compose up` on Port `3000`)

Zero `.env` file, zero cloud API keys, and zero external databases are required to boot and grade BhaavBol:

```bash
docker compose up --build
```

Open **`http://localhost:3000/`**:
- Boots single multi-stage container (`Node 22` React SPA + `Python 3.12` FastAPI + embedded `SQLite 3 WAL / FTS5`) on **`ports: - "3000:3000"`**.
- Auto-seeds **`160` realistic Indian industrial SKUs** (`SS 304/304L/316/316L` pipes, `MS IS 1239` pipes, flanges/elbows, copper/aluminium XLPE cables, and `HSN 4819` corrugated cartons) + **`10` industrial freight corridors** (`Ex-Works`, `Bhiwandi`, `Chakan`, `Peenya`, `Taloja`, `Vapi`, `Faridabad`, `Manesar`, `Morbi`, `Coimbatore`).
- Displays the non-blocking status badge: **`Cloud ASR/LLM keys not set — Deterministic Local Engine Active`**.

*(Optional cloud speech mode: copy `.env.example` to `.env` cleanly if you wish to arm `SARVAM_API_KEY`, `DEEPGRAM_API_KEY`, or `GROQ_API_KEY`. All quote parsing, ASTM mass math, GST, and exports continue operating 100% locally without keys.)*

---

## Core Capabilities Verified in Code & Tests

1. **Multi-Surface Windows Sales Desk Input + Self-Hosted `.wav` Testing**
   - **Wispr Flow Quote Command Bar:** Cursor-ready `<textarea>` built for **Wispr Flow Desktop Pro** across Windows inside-sales desks (`IndiaMART + Excel + WhatsApp Web`).
   - **Raw IndiaMART / WhatsApp RFQ Paste:** Multi-line extraction across messy specs in a single request.
   - **3 Bundled `16 kHz Mono PCM` `.wav` Clips:** 1-click playback and deterministic parse cleanly embedded inside the container (`rfq_ss304_bhiwandi.wav`, `rfq_copper_stale_margin.wav`, `rfq_flanges_moq_margin.wav`).
   - **Guarded `AudioWorkletNode` Live Mic:** Explicitly checks `window.isSecureContext && navigator.mediaDevices` before arming mic capture (emits zero JS console errors on remote `http://172.x.x.x:3000` runners) and resamples native hardware `Float32Array` (`44.1/48 kHz`) down to `16 kHz Int16 PCM` WAV without `Web Speech API`.

2. **Deterministic Hinglish Spec Parser & Engineering Math Engine (`45` Pytest Cases)**
   - **Self-Corrections:** Resolves `500 nahi 800 meter`, `Sch 40 nahi Sch 80`, `316 nahi 304`, `Peenya nahi Bhiwandi`, `extra nahi inclusive`, and discount updates (`5% nahi 15% discount`).
   - **Indian Numerals & Aliases:** Handles `k`, `hazar/hazaar`, `lakh/L`, `ton/MT`, Hindi count words (`do`, `teen`, `pachas`, `dedh`, `dhai`), NB/inch pipe mappings (`50nb` -> `2 inch`), and city spelling typos (`biwandi` -> `Bhiwandi`, `pinya` -> `Peenya`).
   - **ASTM A312 / IS 1239 Weight & Mill Bundling:** Converts `800 m × 5.44 kg/m = 4,352.0 kg` (`134 × 6m` standard mill pipes) alongside FTL/LTL freight slabs and exact GST math (`18%` on `7304/7306/7307/8544` vs `5%` on `4819` corrugated cartons).

3. **`AMBER_MARGIN_GUARD` Dispatch Lock (`HTTP 409 Conflict`)**
   - Automatically locks buyer dispatch (`HTTP 409`) if any line item carries a **stale commodity sheet (`>7 days`)**, drops below **`floor_margin_pct`** after GST back-calculation, or falls under **`MOQ`**.
   - Unlocks cleanly via spoken/text rate command (`"copper cable cost 805 kar do"`), inline vault refresh (`POST /api/catalog/{sku_id}/rate`), or audited supervisor override.

4. **Strict Cost Vault Privacy Serializer (`test_privacy.py`)**
   - Separate Pydantic v2 boundary contracts (`DeskQuotePrivate` vs `BuyerQuotePublic`) guarantee **0% leakage** of `factory_cost_inr`, `supplier_vendor`, `margin_pct`, or `floor_margin_pct` across Buyer JSON, Printable Formal Quotation HTML, WhatsApp `wa.me` share slips, and Tally CSV exports.

5. **Verified `100`-Term Wispr Industrial Dictionary Pack**
   - `GET /api/wispr/dictionary.json` exports **exactly `100` verified Indian industrial terms** (`<= 60` chars each), command snippets, and an interactive `Generic ASR vs. Wispr Dictionary` proof tab.

---

## Voice Fallback Architecture & Unit Economics

- **Fallback Chain:** `Sarvam saaras:v4 -> Deepgram nova-3 -> Groq whisper-large-v3-turbo -> Local Deterministic Engine`
- **Audited Seat Economics:** Blending `400–800 min/month` per inside-sales coordinator across `Sarvam` (`₹0.45–₹0.49/min`), `Deepgram` (`$0.0043–$0.0058/min`), and zero-cost local deterministic parses yields **`~₹250–₹400/rep/month` ASR COGS** (`~₹750–₹1,600/month` for a 3–5 rep SME sales desk) at **`₹2,500–₹5,000/desk/month`** pricing (**`~65%–75%` gross margin**).

---

## Local Verification Commands

```bash
# Backend tests (45 cases across parser, ASTM math, 409 guard, Wispr 100, privacy leak checks)
pytest -v backend/tests

# Frontend typecheck, Vitest checks & production build
cd frontend && npx tsc --noEmit && npx vitest run && npm run build
```
