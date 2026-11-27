# Execution Plan: `BhaavBol` — Round 2 Build Sprint (`Nov 27 – Nov 30, 23:59 IST`)

**Target Repository:** `C:\Users\sagar\Projects\bhaavbol` *(single root `docker-compose.yml` -> `3000:3000`)*  
**Remaining Window:** **`~80` hours** (`2026-11-27 15:55 IST` → `2026-11-30 23:59 IST`)  
**Target Weight:** `100%` of Round 2 score (`Voice-first 30% · India relevance 25% · Working product 25% · Originality 20%`)  
**Protected Buffer:** Reserve **`Nov 30 10:00–21:30 IST`** strictly for Docker verification, 1080p demo recording, PDF deck export, and incognito clean-room submission (`>= 2.5h` before midnight hard cutoff).

---

## 1. Detailed Build & Verification Task Matrix (`T-01`–`T-14`)

| Task | Module & Concrete Deliverables | Maps To (`PRD`/`RT`/`Override`) | Verification Command / Check |
|---|---|---|---|
| **`T-01`** | **Repo Root & `AGENTS.md`**<br>`AGENTS.md` (embedding all live HackOS rules + Overrides 1–9), `.gitignore`, `.env.example`, `README.md` | Overrides `1, 2, 8, 9` | Confirm `.env` excluded; `AGENTS.md` contains all 9 overrides & COGS math. |
| **`T-02`** | **Auto-Seeded `SQLite FTS5` Cost Vault (`~160` SKUs + `10` Hubs)**<br>`backend/db.py` (`skus`, `skus_fts`, `freight_hubs`, `quotes` DDL + real ASTM A312 `kg/m` factors, HSN `7304/7306/7307/8544/4819` with `5%` on cartons, intentional `>7d` stale alloy entries) | `FR-001`, `AC-001`, `RT-08`, Override `5` | `pytest -k test_seed` -> `sku_count >= 150`, zero `.env` needed, cold seed `< 2.0s`. |
| **`T-03`** | **Strict Privacy Boundary Schemas**<br>`backend/schemas.py` (`DeskQuotePrivate`, `DeskLinePrivate`, `BuyerQuotePublic`, `BuyerLinePublic`) | `FR-006`, `AC-010`, `RT-03`, Override `6` | `pytest backend/tests/test_privacy.py` -> asserts `0` occurrences of cost/vendor/margin fields in Buyer JSON, HTML, `wa.me`, Tally CSV. |
| **`T-04`** | **Deterministic Hinglish Spec Parser (`>=25` Pytest Cases)**<br>`backend/parser.py` (clause splitter, `nahi/cancel` self-corrections, `k/hazar/lakh/ton` numerals, `Sch 10/40/80`, `kg<->m` & `6m` lengths, `gst_mode`, cluster fuzzy matching, rate-update intent) | `FR-003`, `FR-004`, `AC-003`, `AC-004`, `RT-05`, Override `4` | `pytest backend/tests/test_parser.py` -> **`>= 25` cases pass** across unseen arbitrary phrasings in `< 40 ms` p95. |
| **`T-05`** | **Engineering Math, Freight & `AMBER_MARGIN_GUARD`**<br>`backend/quote_engine.py` (`extra` vs `inclusive` GST math, FTL/LTL freight, `STALE_COMMODITY_RATE >7d`, `BELOW_FLOOR_MARGIN`, `BELOW_MOQ`, `HTTP 409` dispatch gate) | `FR-005`, `AC-005`–`AC-009`, `RT-06`, `RT-07` | `pytest backend/tests/test_margin_guard.py` -> asserts `409 Conflict` when locked, unlocks on rate refresh or `override_approved=true`. |
| **`T-06`** | **`100`-Term Industrial Wispr Dictionary + Comparison Data**<br>`backend/wispr.py` (exact `100` unique verified terms `<= 60` chars + `/rfq`, `/rate-update`, `/bhiwandi` snippets + Generic ASR vs Dictionary comparison cases) | `FR-007`, `AC-013`, `RT-10`, Override `7` | `pytest backend/tests/test_wispr.py` -> asserts `len(dictionary) == 100`, max term len `<= 60`. |
| **`T-07`** | **3 Bundled Noisy Hinglish `.wav` Clips + Optional Cloud ASR**<br>`backend/fixtures/*.wav`, `backend/asr.py` (`Sarvam -> Deepgram -> Groq -> Local Engine`, graceful key-not-set response) | `FR-002`, `FR-008`, `AC-002`, `AC-014`, Overrides `2, 3` | Real valid RIFF `16 kHz mono` WAV headers verified; `/api/status` & `/api/asr/transcribe` pass cleanly with zero keys. |
| **`T-08`** | **FastAPI Endpoints, Raw RFQ Dump Parser & Exports**<br>`backend/app.py` (all `/api/*` routes, Printable Formal Quote HTML `EST/QUO`, masked `wa.me` builder, Tally CSV exporter, SPA static fallback) | `FR-001`–`FR-008`, `AC-012` | `pytest backend/tests/test_api_keyless.py` passes all endpoints cleanly without `.env`. |
| **`T-09`** | **Frontend Audio Safety Helper (`isSecureContext` + `Float32->Int16`)**<br>`frontend/src/audio/capture.ts` | `NFR-003`, `AC-015`, `RT-04`, Override `3` | Zero `SpeechRecognition`; zero runtime error when `window.isSecureContext === false`; unit-tested downsampling helper. |
| **`T-10`** | **Frontend UI Build (`frontend-design` Crafted, Self-Hosted)**<br>`QuoteDeskView`, `BuyerPreviewDrawer`, `WisprProofPanel`, `VaultRateModal`, Light/Dark support, Responsive Desk + Mobile safety | `FR-001`–`FR-008`, `NFR-005`, `AC-016` | `npx tsc --noEmit && npm run build`; `grep` verifies `0` Google Fonts / CDN / WASM remote URLs in `frontend/dist`. |
| **`T-11`** | **Multi-Stage `Dockerfile` + Root `docker-compose.yml` (`3000:3000`)**<br>Single container Node SPA -> Python `:3000` | `NFR-001`, `RT-02`, Override `1` | `docker compose up --build -d` -> `GET http://localhost:3000/` returns React HTML; `/api/status` reports `sku_count >= 150`. |
| **`T-12`** | **Headless E2E Browser & Remote-Origin Simulation QA**<br>Playwright smoke against live `http://localhost:3000` + `http://127.0.0.1:3000` + insecure `mediaDevices: undefined` simulation | `AC-014`, `AC-015`, `NFR-003` | `0` uncaught console/page errors; 0 failed network requests; all 5 flows verified visually with screenshots. |
| **`T-13`** | **`<= 2:45` YouTube Demo + Text-First Pitch Deck PDF**<br>Live screen + voice demo video + crisp selectable-text PDF (`<= 12` slides) | HackOS Deliverables 2 & 3 | `ffprobe` confirms `<= 180s` + audio; `pdftotext` / text extraction confirms crisp readable deck text. |
| **`T-14`** | **Clean Git Push + Logged-Out Public Verification + Submit** | HackOS Deliverables 1–4 | Public repo clones cleanly + `docker compose up` works on clean directory; submit `>= 2h` before `Nov 30 23:59 IST`. |

---

## 2. Sprint Timebox Schedule (`Nov 27 – Nov 30`)

* **Day 1 (`Nov 27` Afternoon–Night):** Complete `T-01` through `T-08` (full Python backend, SQLite FTS5 `~160` SKUs, deterministic parser, GST/freight math, `AMBER_MARGIN_GUARD`, cost masking, `100`-term Wispr pack, `>= 25` pytest suite green).
* **Day 2 (`Nov 28` Morning–Evening):** Complete `T-09` through `T-12` (self-hosted React/Vite UI crafted cleanly, `isSecureContext` audio safety, multi-stage `Dockerfile` + `docker-compose.yml`, keyless Docker verification on `:3000`, Playwright verification).
* **Day 3 (`Nov 29`):** Final polish (atomic commits check, clean UI screenshots, test deck generation script, ensure Flagsmith hackathon also wrapped smoothly before 8:00 PM IST).
* **Day 4 (`Nov 30`):** Code freeze `10:00 AM IST` → Record & review **`2:30`** 1080p demo video → Generate text-first **PDF Pitch Deck** → Clean-room clone & `docker compose up` verification → Submit cleanly on `hackos.scaler.com/wispr/` before **`20:00 IST`** (4h before hard cutoff `23:59 IST`).

---

## 3. Scope-Cut Safety Ladder (Protect `docker compose up` `:3000` Stability)
If time compresses:
- **NEVER CUT (Tier 0):** Root `docker-compose.yml` on `:3000`, keyless zero-`.env` boot, deterministic Hinglish parser + `>=25` tests, `kg ↔ m` + GST extra/inclusive math, `AMBER_MARGIN_GUARD` (`HTTP 409`), cost/margin Pydantic stripping (`test_privacy.py`), Raw RFQ Paste, `100`-term Wispr Pack + comparison proof, 3 `.wav` samples, self-hosted assets.
- **Simplify If Needed (Tier 1):** Keep Formal Quotation HTML downloadable + clean `@media print` instead of adding heavy server-side PDF rendering C-libraries (`WeasyPrint`/`wkhtmltopdf`) that bloat Docker images; keep Pitch Deck generated cleanly via Playwright HTML-to-PDF (`chrome --headless` / Chromium) or ReportLab pure Python so selectable text is crisp.
