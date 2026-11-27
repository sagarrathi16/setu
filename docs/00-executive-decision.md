# Executive Decision Gate E: `BhaavBol` — India Runs on Voice

**Event:** India Runs on Voice | A Scaler × Wispr Flow Hackathon (`https://hackos.scaler.com/wispr/`)  
**Finalized Pick:** **`BhaavBol`** *(Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk for IndiaMART / TradeIndia Suppliers)*  
**Round 2 Form Config:** Basis: **`A new idea`** *(zero R1 penalty per live HackOS FAQ)* · Theme: **`Livelihoods and small business`** · Deadline: **`2026-11-30 23:59 IST`**  
**Previous Pivots Archived/Superseded:** `KhataVoice` (`Project 101` — kiranatech tarpit & Play Store overlap), `CounterFlow` (`V2` — pharmacy ERP cliché risk), `DealBot` (superseded here — B2B SME sales desks offer **5x–10x ACV**, **100% desktop Wispr alignment**, zero *4B Networks* scar tissue, and deeper math moats).  
**Gate Status:** **`LOCKED FOR IMMEDIATE BUILD AT C:\Users\sagar\Projects\bhaavbol (OR C:\Users\sagar\Projects\dealbot IF KEPT) — READY TO SCAFFOLD`**

---

## 1. Executive Verdict & Why `BhaavBol` Beats `DealBot` for Top 15

1. **Same Speed-to-Reply Urgency, Zero Informal Broker Chaos:**
   - Verified 2025–2026 IndiaMART behavior shows BuyLeads for industrial goods (`SS 304 Sch-40 pipes`, fittings, cables, packaging) are broadcast to multiple matching suppliers simultaneously; **first 1–5 minute substantiated quotes win orders worth ₹50,000–₹10,00,000**.
   - Unlike informal solo rental brokers (`DealBot`), **200,000+ Indian SME manufacturers and industrial distributors** already spend **`₹30,000–₹3,00,000/year`** buying IndiaMART/TradeIndia leads, run **`2–10` rep inside-sales desks on desktop PCs**, and depend on **`kg ↔ meter` engineering math + volatile steel/copper rates + freight** before hitting Send.
2. **100% Native Desktop Fit for Wispr Flow (`G2` Load-Bearing):**
   - Zero scooter/mobile vs Android UPI Accessibility contradiction: SME sales coordinators spend 8 hours/day in IndiaMART Lead Manager, Excel cost sheets, WhatsApp Web, and Tally on Windows PCs — the exact environment built for **Wispr Flow Pro (`FLOW4SCALER`)**, our **100-term verified alloy/HSN/cluster Dictionary Pack**, and **Command Mode** inline spec adjustments.
3. **Together Fund & Nexus VP Bullseye + Honest Unit Economics (Override #9 Verified):**
   - Multi-rep desk SaaS at **`₹2,500–₹5,000/month` (`3–5` reps)** against realistic blended ASR/LLM COGS (`~₹250–₹400/month` per rep across `40–80` clips/day = `~₹750–₹1,600/month` per desk across **`Sarvam → Deepgram → Groq Whisper → Local Deterministic Engine`**) produces an honest, defensible **`~65–75%` gross margin**.
   - Local-first `SQLite FTS5` Cost Vault resolves why IndiaMART or AiSensy bots cannot copy this: factories refuse to upload private raw-material costs and floor margins onto public lead portals.

---

## 2. Hard Hackathon Compliance & Architecture Overrides Baked In

1. **Docker-First Single-Container Boot (`docker-compose.yml` -> `3000:3000`):** Multi-stage container serving self-hosted React/Vite SPA + FastAPI + embedded `SQLite FTS5` on port `3000`. Zero Postgres/Redis sidecars, zero external CDN dependencies.
2. **100% Keyless Default Boot (Zero `.env` Required):** Starts cleanly on `:3000` with `150+` realistic industrial SKUs (`~150–180`), **3 bundled noisy Hinglish `.wav` RFQ clips**, deterministic parser (`>=25` pytest cases), and non-blocking `"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"` badge.
3. **Safe Browser Mic (`window.isSecureContext` Guarded):** Works natively on HTTPS/localhost via `AudioWorkletNode` (`Float32Array` → explicit `16 kHz Int16 PCM` downsampling) and degrades gracefully on remote HTTP Docker graders (`http://172.x.x.x:3000`) with zero runtime errors.
4. **Zero-Leak Margin Vault Protection:** Dual-view serializer strips `factory_cost_inr`, `supplier_vendor`, `margin_pct`, and `floor_margin_pct` strictly from all buyer JSON payloads, Quote Cards, and `wa.me` links (enforced by automated `pytest` assertions).
5. **`AMBER_MARGIN_GUARD` Safety State Machine:** Automatically locks Quote Dispatch (`HTTP 409`) whenever (a) quoted price drops below `floor_margin_pct`, (b) MOQ or standard mill-length rounding is violated, or (c) commodity input rate (`rate_updated_at`) is **`> 7 days` stale**.
6. **Strict Scope Discipline (`<= 3:00` Demo + Focused Build):** Built deeply around industrial metals/pipes, fittings, cables, and packaging RFQs — **zero** horizontal retail switchers, **zero** `.ics` export, **zero** live Meta WABA webhook gating, **zero** padded 1,000-term dictionaries, and **zero** login walls blocking `:3000`.
