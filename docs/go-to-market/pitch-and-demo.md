# Go-To-Market, Demo Script & Text-First PDF Pitch Deck: `BhaavBol`

**Event:** India Runs on Voice | A Scaler × Wispr Flow Hackathon (`https://hackos.scaler.com/wispr/`)  
**Product:** **`BhaavBol`** *(Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk)*  
**HackOS Submission Selections:** Basis: **`A new idea`** · Theme: **`Livelihoods and small business`** · Deadline: **`2026-11-30 23:59 IST`**

---

## 1. Exact `2:35` YouTube Demo Script (Strictly `<= 3:00` Unlisted/Public)

### `0:00 – 0:25` | Hook: IndiaMART Speed-to-Quote Urgency & Keyless `:3000` Boot
* **On-Screen Action:**
  - Start on terminal/browser showing `docker compose up` -> `http://localhost:3000` opening the crisp `BhaavBol` Desktop Quote Desk with zero `.env` / zero keys (`"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"`).
  - Highlight an incoming messy Hinglish IndiaMART / WhatsApp BuyLead: `"SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive kal tak quote bhejo."`
* **Spoken Narration:**
  > *"Across India, 200,000+ SME manufacturers spend up to ₹3 lakh a year buying IndiaMART BuyLeads. When a steel or cable RFQ drops, the first two suppliers to reply accurately win a ₹50,000 to ₹10 lakh order. Yet inside-sales desks burn 20 minutes flipping between Excel rate sheets, pipe weight-per-meter formulas, and Tally. BhaavBol turns messy Hinglish specs into a margin-verified quote in under 15 seconds."*

### `0:25 – 1:05` | Live Extraction, Engineering Math & Stale Alloy Guard (`AMBER_MARGIN_GUARD`)
* **On-Screen Action:**
  - Click bundled **`rfq_ss304_bhiwandi.wav`** (or dictate via **Wispr Flow Desktop Pro** into the Quote Command Bar) AND run a multi-line **`Paste Raw IndiaMART RFQ`** covering `SS 304 2" Sch 40` (`800m`) + `XLPE Copper Armoured Cable` (seeded as `12 days stale`).
  - Show deterministic breakdown live: `"500 nahi 800 meter"` resolved, ASTM weight **`800 m × 5.44 kg/m = 4,352.0 kg` (`134 × 6m mill pipes`)**, Bhiwandi freight, and clean `GST Inclusive` base back-calculation (`HSN 7306 · 18%` vs `HSN 4819 · 5%`).
  - Show **`AMBER_MARGIN_GUARD`** locking dispatch (`HTTP 409`) because Copper Cable cost rate is `12 days old (>7d threshold)` AND an attempted `12%` discount drops net margin below floor!
* **Spoken Narration:**
  > *"Look carefully at what just happened in one breath: BhaavBol caught the self-correction from 500 to 800 meters, computed 4,352 kg from real ASTM Schedule-40 density math, factored Bhiwandi freight, and mathematically separated 18% inclusive GST. Even better, AMBER_MARGIN_GUARD blocked quote dispatch automatically — flagging a 12-day-stale copper rate and preventing a margin-negative discount."*

### `1:05 – 1:40` | Spoken Cost Vault Refresh + Strict Zero-Leak Buyer Dispatch
* **On-Screen Action:**
  - Dictate/enter rate refresh: `"SS 304 rate update 255 kar do"` / update stale copper rate → `rate_age_days` resets to `0`, guard turns **`GREEN_READY`**.
  - Click **`Preview & Dispatch`** → show **Desk Private View (`Cost ₹255/kg · Floor 12% · Margin 15.8% · Jindal Mill`)** side-by-side against **Buyer Public Output (`Formal Quotation QUO-2026`, `wa.me` slip, Tally CSV)** where cost, vendor, and margins are strictly stripped.
* **Spoken Narration:**
  > *"With one spoken update, our private SQLite cost vault refreshes safely and unlocks dispatch. And notice why factories never upload this data to portals: BhaavBol strips 100% of factory cost, vendor names, and margin floors from every Buyer Quote, WhatsApp link, and Tally export."*

### `1:40 – 2:10` | 100% Desktop-Native Wispr Flow Pro Integration (`G2`)
* **On-Screen Action:**
  - Open **Wispr Flow Proof Panel** → toggle interactive **`Generic ASR vs. 100-Term Wispr Dictionary`** (`"3 not 4 SS pipe shedule forty biwandi"` → exact `"SS 304 Sch 40 Bhiwandi HSN 7306"`).
  - Click **`Export 100-Term Industrial Dictionary Pack (.json)`** and demonstrate Command Mode polish inside the Quote Command Bar.
* **Spoken Narration:**
  > *"Unlike scooter-only workflows where mobile dictation clashes with UPI permissions, SME sales reps work all day on Windows desktops across IndiaMART and WhatsApp Web. BhaavBol pairs a cursor-native Quote Command Bar with an exportable 100-term alloy, schedule, and HSN Wispr Dictionary — fixing real industrial jargon mangling."*

### `2:10 – 2:35` | Keyless Resilience, COGS Math & Close
* **On-Screen Action:**
  - Highlight status card showing fallback chain **`Sarvam -> Deepgram -> Groq Whisper -> Local Deterministic Engine`** and honest B2B economics (**`₹2,500–₹5,000/mo`** per 3–5 rep desk · **`~₹250–₹400/rep/mo`** COGS · **`~65–75%`** gross margin).
* **Spoken Narration:**
  > *"Running completely keyless right inside docker compose on port 3000—with automatic fallback from Sarvam and Deepgram down to deterministic parsing—BhaavBol scales profitably at ₹2,500 to ₹5,000 per sales desk. Thanks for watching."*

---

## 2. Full 10-Slide Text-First Pitch Deck PDF Copy (Selectable Text Standard)

*(Per HackOS rule: **"We read the words in your deck, not the pictures, so write your key points as text."** Build cleanly in selectable HTML->PDF (`<= 30` pages, 10 tight slides).)*

### Slide 1 — `BhaavBol`: Voice-First B2B RFQ-to-Quote Desk
- **Headline:** First 2 Suppliers to Quote Win the Order on IndiaMART. We Take Quotation Time From 25 Minutes to 15 Seconds.
- **Subhead:** Voice-First Engineering Spec Parser, Supplier-Owned Private Cost Vault, and Margin Staleness Guard for Indian SMEs.
- **Category:** Round 2 Submission · Livelihoods and Small Business · Built for Windows Inside-Sales Desks + Wispr Flow Desktop.

### Slide 2 — The Problem: Losing High-Ticket Orders to Slow Excel Quote Math
- When a contractor posts an industrial BuyLead on IndiaMART or TradeIndia (`₹50,000–₹10,00,000` ticket), the lead broadcasts concurrently to competing suppliers.
- **Speed Window:** Responses inside **1–5 minutes** get shortlisted; slow vendors replying after 20–30 minutes lose the buyer.
- **Why Speed Is Hard:** Real B2B RFQs aren't simple counts—buyers speak chaotic Hinglish with mid-call changes (*"304 SS pipe 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive"*). Reps manually compute ASTM `kg/meter` weights, `6m` mill lengths, LTL/FTL transport, and GST while avoiding outdated steel/copper sheets.

### Slide 3 — Solution: `BhaavBol` (Voice -> Engineering Math -> Safe Quote)
- **Raw RFQ / Wispr Dictation Input:** Accepts desktop Wispr Flow dictation, chaotic IndiaMART/WhatsApp copy-paste, or mic/audio input.
- **Deterministic Spec & Weight Engine:** Resolves Hinglish self-corrections, calculates exact **`meter ↔ kg`** density weights (`ASTM A312` `0.02491` factor, `6m` bundling), selects verified HSN GST slabs (`18%` pipes/cables/fittings, `5%` HSN `4819` corrugated cartons), and adds corridor freight (`Bhiwandi`, `Chakan`, `Peenya`).
- **`AMBER_MARGIN_GUARD`:** Hard locks dispatch (`HTTP 409`) whenever commodity cost is `> 7 days` stale, order falls below MOQ, or net margin drops below `floor_margin_pct`.
- **Margin-Masked Outputs:** Emits Formal Commercial Quotation (`EST/QUO`), masked `wa.me` reply, and Tally CSV with **0% leakage** of internal costs, vendors, or floor margins.

### Slide 4 — Who It Is For & Addressable Indian Market
- **Initial Beachhead (`200,000+` Paying Suppliers):** Active SME manufacturers and industrial distributors already spending `₹30,000–₹3,00,000/year` on IndiaMART/TradeIndia BuyLeads across **Pipes/Metals, Fittings/Valves, Industrial Cables, and Packaging** in clusters like Bhiwandi, Chakan, Peenya, Taloja, Vapi, Faridabad, Morbi, and Coimbatore.
- **Target Buying Unit:** Multi-rep inside-sales desk (`2–10` coordinators working on Windows PCs inside IndiaMART Lead Manager, Excel, and WhatsApp Web — avoiding mobile UPI Accessibility barriers completely).
- **Daily Desk Cadence:** `30–60` quote & rate checks/day across multi-rep sales teams (`5x–10x` higher ACV than retail consumer/khata software).

### Slide 5 — Why Now & Why Wispr Flow Is Essential (`30% Voice-First`)
- Standard generic dictation mangles Indian industrial grades (*"3 not 4 pipe shedule forty biwandi HSN seven three zero six"*).
- `BhaavBol` pairs Wispr Flow Desktop Pro (`FLOW4SCALER`) directly with our exportable **100-Term Industrial Dictionary Pack** (`ASTM A312`, `Sch 40/80`, `IS 1239`, HSN codes, delivery hubs) + cursor-aware **Quote Command Bar** inside the exact desktop browser workflow reps already inhabit.

### Slide 6 — Competitive Moat: Why IndiaMART, Tally & Chatbots Fail Here
- **IndiaMART Bots (`AiSensy / BotReply / TailorTalk`):** Only fire templated *"share specs"* greetings or outbound calls (`₹4/min`). They cannot price quotes accurately because **SMEs refuse to upload private supplier rates and floor margins to portals**. `BhaavBol`'s supplier-owned local SQLite Cost Vault eliminates poaching/leak fear.
- **ERP Systems (`Tally Prime / Marg / Excel`):** Great post-sale accounting ledgers, terrible 1–5 minute Hinglish pre-order quotation calculators.
- **Not Retail Khata (`KhataVoice`):** Solves pre-order engineering spec math & metal-rate volatility, never *udhaar*.

### Slide 7 — Product Proof & Architecture Highlights (`Docker Keyless`)
- Single multi-stage **`docker-compose.yml` (`3000:3000`)** container starting cleanly with **zero `.env` and zero API keys**.
- **Pre-seeded Private Vault:** `~160` industrial SKUs across `10` corridors + self-hosted React SPA + zero external runtime CDNs.
- **Enforced Safety Tests:** `>= 25` deterministic parser unit tests, `HTTP 409` stale-rate & discount locks, and automated `test_privacy.py` asserting zero factory cost or margin % leakage in any Buyer output.

### Slide 8 — Dependencies, Risks & Fallback Plan *(Explicit HackOS Requirement)*
| Dependency | Role | Risk if Costly or Unavailable | Concrete Mitigation & Fallback Already Built |
|---|---|---|---|
| **Sarvam AI (`saaras:v4`)** | Primary Indic Hinglish cloud ASR (`₹0.45–₹0.49/min`) | `₹100` free credit cap (`402`), latency spikes, or API outage | Circuit breaker auto-fails over to **Deepgram `nova-3`** (`$0.0043–$0.0058/min`), then **Groq `whisper-large-v3-turbo`**, then **Local Deterministic Engine**. |
| **Wispr Flow Pro** | Primary desktop dictation & 100-term dictionary OS layer | Rep lacks active Pro license or offline browser grading environment | Cursor-focused `<textarea>` Quote Bar + **Raw RFQ Dump Paste** + **Local Guarded Mic / Bundled WAV** + `Deterministic Parser` maintain `100%` core quote functionality even cleanly without Wispr installed. |
| **Browser Microphone (`AudioWorklet`)** | Live speech recording on desk PCs | Remote HTTP origins (`http://172.x.x.x:3000`) block `mediaDevices` | Explicit `window.isSecureContext` guard skips mic without errors; UI shifts cleanly to text/paste & 3 local `.wav` fixtures. |
| **Raw Material Volatility** | Supplier steel/copper base sheets | Quotes sent on stale sheets bleed profits | Mandatory `AMBER_MARGIN_GUARD` (`>7d` staleness lock) forces inline spoken cost check before dispatch. |

### Slide 9 — Unit Economics & Pricing *(Audited Real Numbers)*
- **Verified ASR/LLM COGS:** `40–80` clips/day (`~400–800` min/mo per active sales rep) across `Sarvam` (`₹0.45–₹0.49/min`) / `Deepgram` (`$0.0043–$0.0058/min`) blends to **`~₹250–₹400/month` per active seat** (`~₹750–₹1,600/month` for a `3–5` rep desk; deterministic parses cost `₹0`).
- **SaaS Desk Pricing:** **`₹2,500–₹5,000/month`** per `3–5` rep SME sales desk.
- **Realistic Gross Margin:** **`~65%–75%`** at scale (honest B2B software economics — zero unrealistic `₹45/mo` claims; 1 saved ₹1.5L IndiaMART order pays for 3+ years of subscription).

### Slide 10 — Launch Plan & Path to Bengaluru Finale (`Dec 13`)
- **Weeks 1–4 (`First 50 Desks`):** Targeted onboarding across **Bhiwandi (Mumbai), Chakan (Pune), and Peenya (Bengaluru)** industrial pipe/cable trader associations and IndiaMART seller agencies (`₹999` starter single-seat onboarding -> `₹2,500–₹5,000/mo` multi-rep desk upgrade).
- **Organic Loop:** Every Formal Quotation footer carries clean trust attribution (`Verified Spec Quote generated via BhaavBol`) seen by B2B procurement buyers who are themselves suppliers on IndiaMART.
- **Dec 13 Finale Extension:** Add live Tally Prime XML direct voucher import + IndiaMART Lead Push webhook receiver + multi-rep approval queues atop this exact core engine.
