# Stage 2C Independent Blind Red-Team Report: `BhaavBol` (`Round 2 Deep Audit`)

**Target Product:** **`BhaavBol`** *(Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk)*  
**Audited Baseline:** `research/b2b-rfq-ground-report.md` · `research/event-and-rules.md` · `research/sponsor-technology.md` · **Overrides `1–9`** · **Live HackOS Round 2 Rules (`2026-11-27`)**

---

## Executive Verdict: `GO` *(Contingent on Enforcing All 12 Red-Team Defenses `RT-01`–`RT-12`)*

Switching to **`BhaavBol`** gives a huge advantage on Desktop Wispr Flow alignment, B2B ACV, and VC thesis fit—**but only if we ruthlessly defend against 12 specific technical, UX, grading, and investor attack lines before writing code.**

---

## 1. Adversarial Judge & VC Interrogation Breakdown

### 1.1 Attack 1 — Rahul Mathur (`DeVC`) & Together Fund: *"Isn't this just 'Voice Invoicing / Tally Wrapper #47'—a renamed KhataVoice?"*
- **Why Teams Fail This Attack (`20% Originality`):** Calling an output *"GST Bill PDF"* triggers instant investor fatigue with voice-khata/billing wrappers.
- **Architectural Separation (`RT-01`):**
  1. `BhaavBol` NEVER positions around post-sale shop billing or consumer *udhaar*. It targets the **pre-order 1–5 minute IndiaMART BuyLead speed race**, where **zero transaction exists yet** and getting freight + weight + margin wrong costs `₹50,000+` on one trade.
  2. Real **ASTM A312 / IS 1239 engineering conversion math** (`meter ↔ kg` using `(OD - WT) * WT * 0.02491` & `6.0m` mill-length rounding) and **weekly alloy staleness locks (`>7d`)** do not exist in khata apps.
  3. All generated buyer documents strictly say **`FORMAL COMMERCIAL QUOTATION (EST/QUO)`**, never `"Tax Invoice"`.

### 1.2 Attack 2 — Nimisha Mehta (`Wispr India`): *"Why won't an SME just type in Excel + WhatsApp? If I delete Wispr Flow from BhaavBol, what breaks?"*
- **Why Teams Fail This (`30% Voice-First` & Sponsor `G2`):** If a user can simply click sample buttons and Wispr sits disconnected on the side, Wispr leadership flags cosmetic sponsor placement.
- **Architectural Separation (`RT-06`):**
  1. Inside sales reps juggle phone calls with factory floor buyers while looking at **IndiaMART Lead Manager**, **Excel cost cards**, and **WhatsApp Web** on a Windows PC—Dictating *"304 grade 2 inch Sch 40 500 nahi 800 meter Bhiwandi rate check karo, 3% chhodo, GST inclusive quote nikaalo"* beats alt-tabbing across 4 sheets and calculators (`~20 min -> <15s`).
  2. Generic dictation mangles Indian industrial jargon (*"SS 304 Sch 40 Bhiwandi HSN 7306"* → `"3 not 4 pipe shedule forty biwandi"`). `BhaavBol` ships a downloadable **`100`-Term Verified Alloy/Schedule/HSN/Hub Wispr Dictionary Pack**, a cursor-focused **Deal Command Bar** (supporting Wispr **Command Mode** inline rewrites), AND a live side-by-side **`Generic ASR vs. Wispr Dictionary`** accuracy proof card on screen.

### 1.3 Attack 3 — Nexus VP / B2B SaaS Partners: *"Won't IndiaMART, AiSensy, or Tally just crush this natively?"*
- **Defense Built Into Architecture (`RT-08`):**
  - **Why IndiaMART / TradeIndia Cannot Own This:** Indian wholesalers guard **two crown jewels**: (a) exact factory vendor purchase rates (`cost_rate`), and (b) minimum margin floors (`floor_margin_pct`) + customer-tier discounts. Factories refuse to upload private volatile cost spreadsheets onto IndiaMART's marketplace cloud (`AiSensy / BotReply` only fire dumb template replies *"please share specs"*).
  - **Supplier-Owned Local Vault (`SQLite FTS5`):** Keeps private cost & margin data strictly inside the wholesaler's container/desk instance while stripping every rupee of cost/margin before emitting any buyer-facing `BuyerQuotePublic` document (`RT-03`).

### 1.4 Attack 4 — Automated HackOS Docker Runner: *"container starts with zero `.env`, zero API keys, and opens on `http://172.x.x.x:3000`"*
- **Why Most Hackathon Repos Crash Here (`RT-02`, `RT-04`, Override `1–3`):**
  1. Separate Vite (`:5173`) vs FastAPI (`:8000`) ports fail single-port checks (`3000:3000`).
  2. Requiring `SARVAM_API_KEY` or `OPENAI_API_KEY` causes HTTP 500 on first request.
  3. Calling `navigator.mediaDevices.getUserMedia` or `AudioWorklet` unguarded on insecure HTTP non-localhost origins (`http://172.x.x.x:3000`) throws uncaught JS TypeErrors.
  4. Fetching Google Fonts or `@ricky0123/vad-web` ONNX WASM over external CDNs fails in isolated containers.
- **Defense:** Single multi-stage container serving self-hosted React SPA + FastAPI on `:3000`, zero `.env` / zero external CDNs, non-blocking keyless status badge (`"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"`), strict `window.isSecureContext` guard, **3 bundled playable `.wav` Hinglish RFQ clips**, and deterministic parser tested by `>= 25` pytest cases.

---

## 2. Full Edge-Case & Red-Team Registry (`RT-01`–`RT-12`)

| Lock ID | Severity | Edge Case / Attack Scenario | Concrete Engineering & Test Guarantee |
|---|---|---|---|
| **`RT-01`** | `BLOCKER` | **Voice-Billing / Khata Clone Confusion** | Copy, headings, exported quote (`QUO-*`), and Tally CSV strictly framed around B2B pre-order RFQs, weights & margin protection. |
| **`RT-02`** | `BLOCKER` | **Docker Single-Port & Keyless Boot Failure** | Root `docker-compose.yml` -> `3000:3000`; `0` `.env` required; `0` Postgres/Redis; `0` runtime external CDNs (`pytest` + fresh container smoke test). |
| **`RT-03`** | `BLOCKER` | **Cost Vault Leak Into Buyer Outputs** | Pydantic `BuyerLinePublic` / `BuyerQuotePublic` strictly excludes `factory_cost_inr`, `supplier_vendor`, `margin_pct`, `floor_margin_pct`, `rate_age_days`; asserted by `test_privacy.py` across JSON, HTML Quote Card, & `wa.me` links. |
| **`RT-04`** | `BLOCKER` | **HTTP `172.x.x.x:3000` Non-Secure Origin Mic Crash** | Strict `window.isSecureContext && navigator.mediaDevices?.getUserMedia` check; disables mic gracefully without runtime errors and spotlights **3 bundled `.wav` clips**, **Quote Command Bar**, & **Paste Raw RFQ**. Downsamples `Float32Array` → `16 kHz Int16 PCM` when active; `0` `Web Speech API` usage. |
| **`RT-05`** | `BLOCKER` | **Unseen Arbitrary Hinglish Query Failure** | Deterministic finite-state parser handles arbitrary word order, `50 hazar`/`1.2L`/`2 ton`, multi-corrections (`"500 nahi 800 mtr"`, `"Sch 40 nahi Sch 80"`), `kg ↔ mtr`, fuzzy SKUs/cities; enforced by **`>= 25` pytest cases**. |
| **`RT-06`** | `BLOCKER` | **Silent Dispatch of Stale Commodity (`>7d`), Below-Floor Margin, or `< MOQ`** | `AMBER_MARGIN_GUARD` returns `guard_status = "AMBER_LOCKED"` and `POST /api/quotes/{id}/dispatch` returns **`HTTP 409 Conflict`** until inline rate update (`rate_age_days = 0`), qty adjustment, or explicit Manager Override. |
| **`RT-07`** | `BLOCKER` | **`GST Extra` vs `GST Inclusive` Math Bug** | Supports `gst_mode: "extra" | "inclusive"` deterministically; inclusive back-calculates taxable base (`target / 1.18` or `/ 1.05` on HSN `4819`) without double-taxing; asserted by pytest. |
| **`RT-08`** | `MUST_FIX` | **HSN `4819` (`5%`) vs Pipe/Cable (`18%`) Slab Mismatch** | Stores verified HSN & GST % per SKU (`7304/7306/7307/8544` = `18%`, `4819` cartons = `5%`) rather than hardcoding a uniform `18%`. |
| **`RT-09`** | `MUST_FIX` | **`6.0m` Standard Mill Pipe Length Rounding Mismatch** | When a buyer orders `800m` of `6.0m` mill-length pipes, engine calculates `134 lengths = 804m` (`+4m` trim tolerance notice) explicitly so sales reps quote realistic bundled lengths. |
| **`RT-10`** | `MUST_FIX` | **Wispr Flow Cosmetic Risk ("Delete Test")** | Ships cursor-ready Command Bar, **`100`-term** verified Bengaluru/Industrial Dictionary Pack JSON export, and interactive **`Generic ASR vs. Wispr Dictionary`** side-by-side proof. |
| **`RT-11`** | `MUST_FIX` | **Broken COGS / Margin Claims (`₹45/mo` Legacy Bug)** | Standardized across code telemetry, `README.md`, `AGENTS.md`, and Pitch Deck: `~₹250–₹400/rep/mo` ASR COGS (`~₹750–₹1,600/mo` desk COGS vs `₹2,500–₹5,000/mo` SaaS = `~65–75%` gross margin) + fallback `Sarvam -> Deepgram -> Groq Whisper -> Local Engine`. |
| **`RT-12`** | `NOTE` | **Scope Bloat Threat (`<= 80h` Window)** | Cuts multi-vertical retail switchers, `.ics` export, 1,000-term padded lists, live Meta WABA / IndiaMART credentials, and login/auth walls. |
