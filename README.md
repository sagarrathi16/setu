# Setu — Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk

Built for **India Runs on Voice | Scaler × Wispr Flow Hackathon** *(Theme: **Livelihoods and small business**)*

**Setu** turns messy spoken or pasted Hinglish IndiaMART / WhatsApp BuyLeads into weight-verified, freight-costed, HSN/GST-compliant commercial quotations in **under 15 seconds** — while keeping internal mill purchase costs, supplier vendors, and margin floors sealed inside a local SQLite Cost Vault.

---

## Quick Start (100% Keyless `docker compose up` on Port `3000`)

Zero `.env` file, zero cloud API keys, and zero external databases are required to boot and grade Setu:

```bash
docker compose up --build
```

Open **`http://localhost:3000/`**:
- Boots a single multi-stage container (`Node 22` React SPA + `Python 3.12` FastAPI + embedded `SQLite 3 WAL / FTS5`) on **`ports: - "3000:3000"`**.
- Auto-seeds **`160` realistic Indian industrial SKUs** (`SS 304/304L/316/316L` pipes, `MS IS 1239` pipes, flanges/elbows, copper/aluminium XLPE cables, and `HSN 4819` corrugated cartons) + **`10` industrial freight corridors** (`Ex-Works`, `Bhiwandi`, `Chakan`, `Peenya`, `Taloja`, `Vapi`, `Faridabad`, `Manesar`, `Morbi`, `Coimbatore`).
- Displays **`Cloud ASR/LLM keys not set — Deterministic Local Engine Active`** in the header and directly denies live browser mic capture with **`Live mic denied — API key not set`** while keeping all quoting, WhatsApp export, Cost Vault, Rate List, Voice Pack, and bundled audio samples 100% functional without keys.

*(Optional cloud speech mode: configure `.env` if you wish to arm `SARVAM_API_KEY`, `DEEPGRAM_API_KEY`, or `GROQ_API_KEY` for live browser `Speak` capture. All quote parsing, ASTM mass math, GST, and exports operate deterministically without keys.)*

---

## Core Capabilities Verified in Code & Tests

1. **Dual Voice Capture + Keyless Sample Clips**
   - **Wispr Flow Desktop (`New Quote` Box):** Cursor-ready command box built for **Wispr Flow Desktop Pro** across Windows inside-sales desks (`IndiaMART + Excel + WhatsApp Web`).
   - **In-App `Speak` Mic (`AudioWorkletNode` 16 kHz PCM):** Live voice-activity level meter, quiet-mic DSP normalization & silence trim, audio playback preview, 1-click engine switch (`Sarvam saaras:v4 codemix + 48 B2B keyterms` -> automatic hallucination rescue via `Groq Whisper` -> `Deepgram nova-3`), and explicit keyless block when no cloud keys exist.
   - **3 Bundled `16 kHz Mono PCM` `.wav` Samples:** 1-click playback and parse embedded inside the container (`SS 304 · 800m`, `Copper Cable`, `Pipe + Flange`).

2. **Deterministic Hinglish Spec Parser & Engineering Math Engine (`51` Pytest Cases)**
   - **Self-Corrections:** Resolves `500 nahi 800 meter`, `Sch 40 nahi Sch 80`, `316 nahi 304`, `Peenya nahi, Chakan`, `extra nahi inclusive`, and discount updates (`5% nahi 15% discount`).
   - **Indian Numerals & ASR Rescue:** Handles `k`, `hazar/hazaar`, `lakh/L`, `ton/MT`, Hindi count words (`do`, `teen`, `pachas`, `dedh`, `dhai`), Devanagari specs, NB/inch pipe mappings (`50nb` -> `2 inch`), and city spelling drift (`chakna` -> `Chakan`, `biwandi` -> `Bhiwandi`, `pinya` -> `Peenya`).
   - **ASTM A312 / IS 1239 Weight & Mill Bundling:** Converts `800 m × 5.44 kg/m = 4,352.0 kg` (`134 × 6m` standard mill pipes) and `2.5 ton SS 304 3 inch Sch 40` (`2,500.0 kg ~ 41 × 6m pipes`) alongside FTL/LTL freight slabs and exact GST math (`18%` on `7304/7306/7307/8544` vs `5%` on `4819` corrugated cartons).

3. **Rate Check Profit Guardrail (`HTTP 409 Conflict`)**
   - Locks buyer dispatch (`HTTP 409`) if any line item carries a **stale commodity sheet (`>7 days`)**, drops below **`floor_margin_pct`** after GST back-calculation, or falls under **`MOQ`**.
   - Unlocks via inline **`Update & Unlock`**, spoken/text **`Update Rate`** commands (`"copper cable cost 805 kar do"`), or explicit **`Send Anyway`** override.

4. **Strict Cost Vault Privacy Serializer (`test_privacy.py`)**
   - Separate Pydantic v2 boundary contracts (`DeskQuotePrivate` vs `BuyerQuotePublic`) guarantee **0% leakage** of `factory_cost_inr`, `supplier_vendor`, `margin_pct`, or `floor_margin_pct` across Buyer JSON, Printable Quotation HTML, WhatsApp `wa.me` share slips, and Tally CSV exports.

5. **Verified `100`-Term Wispr CSV Dictionary Pack (`Voice Pack` Tab)**
   - `GET /api/wispr/dictionary.csv` exports a headerless 1-column `100`-term CSV (`wispr-setu-100.csv`, `<= 60` chars/term) matching Wispr Flow Desktop's bulk dictionary import spec (`JSON` also available via `/api/wispr/dictionary.json`).

---

## Voice Fallback Architecture & Unit Economics

- **Fallback Chain:** `Sarvam saaras:v4 (codemix + keyterms) -> Groq whisper-large-v3-turbo -> Deepgram nova-3 -> Local Deterministic Engine`
- **Audited Seat Economics:** Blending `400–800 min/month` per inside-sales coordinator across `Sarvam` (`₹0.45–₹0.49/min`), `Deepgram` (`$0.0043–$0.0058/min`), and zero-cost local deterministic parses yields **`~₹250–₹400/rep/month` ASR COGS** (`~₹750–₹1,600/month` for a 3–5 rep SME sales desk) at **`₹2,500–₹5,000/desk/month`** pricing (**`~65%–75%` gross margin**).

---

## Local Verification Commands

```bash
# Backend tests (51 cases across parser, ASR rescue, ASTM math, 409 guard, Wispr 100, privacy leak checks)
pytest -v backend/tests

# Frontend typecheck, Vitest checks & production build
cd frontend && npx tsc --noEmit && npx vitest run && npm run build
```
