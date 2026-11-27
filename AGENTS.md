# AGENTS.md — `BhaavBol` Engineering & Round 2 Compliance Contract

> **Project:** `BhaavBol` — Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk *(IndiaMART / TradeIndia Suppliers)*  
> **Event:** India Runs on Voice | A Scaler × Wispr Flow Hackathon (`https://hackos.scaler.com/wispr/`)  
> **Submission Deadline:** `2026-11-30 23:59 IST` (`Basis: A new idea` · `Theme: Livelihoods and small business`)  
> **Canonical Docs:** See [`docs/`](./docs/00-executive-decision.md) (`product/PRD.md`, `engineering/architecture.md`, `ideation/red-team-report.md`, `go-to-market/pitch-and-demo.md`, `submission/compliance-checklist.md`).

---

## 1. Mandatory Hackathon Build Requirements (Non-Negotiable)

Every build change and pull/commit MUST satisfy all four HackOS Round 2 rules verbatim:

### [1] Your Code on GitHub (*"If it does not start, your build cannot move ahead."*)
1. Keep the GitHub repository **public** (`https://github.com/sagarrathi16/Project101.git`).
2. Ship a root **`docker-compose.yml`** starting the entire app with **one command (`docker compose up`)**.
3. Expose the app on **`ports: - "3000:3000"`** in `docker-compose.yml`. Opening `http://localhost:3000/` in a browser MUST render the **interactive `BhaavBol` application UI**, never a bare API welcome page or default server screen.
4. **Start cleanly WITHOUT any secret keys** (OpenAI, Google/Gemini, Sarvam, Deepgram, Groq, Wispr). Judges do not inject API keys. If an optional cloud feature needs a key, show a non-blocking `"key not set"` notice while keeping core matching, weight math, margin guards, and quote exports 100% functional.
5. Add **`.env.example`** at repo root with placeholder values. The app MUST boot and run cleanly **without any `.env` file** present.
6. Maintain real atomic Git commits during the hackathon window cleanly exceeding **`>= 300` lines** of original source code.

### [2] Demo Video (YouTube)
- Public or Unlisted URL, **3 minutes (`180s`) or less**, showing the real working app executing end-to-end (`docs/go-to-market/pitch-and-demo.md`).

### [3] Pitch Deck (PDF)
- **Selectable text-first PDF** (*"We read the words in your deck, not the pictures"*), explicitly covering: **(a) Problem & solution**, **(b) Who it is for + market size**, **(c) What it depends on (`Sarvam`, `Deepgram`, `Groq`, `Wispr Flow`) + what happens if tools get costly or stop working**, and **(d) Launch plan**.

### [4] Live Link (Optional)
- Small bonus if reliably working; never a requirement and never host with exposed keys.

---

## 2. Architecture, Product & Anti-Weakness Overrides (Strict Rules)

Where any ambiguity exists, enforce these overrides strictly:

1. **Single Multi-Stage Container (`3000:3000`):** Use root `docker-compose.yml` building `frontend/dist` (`node`) and serving React SPA + FastAPI + embedded `SQLite 3 WAL/FTS5` directly on `:3000`. Zero Postgres, zero Redis, zero sidecar containers.
2. **Keyless Local Engine by Default:** Never gate local functionality behind CLI flags (`--offline-fallback`). Boot cleanly with **zero `.env`**, auto-seed **`~160` realistic Indian industrial SKUs** (`SS/MS Pipes Sch 10/40/80`, `Flanges/Valves`, `Copper/Al Cables`, `Corrugated Boxes`) + `10` freight hubs, and display **`"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"`** when optional cloud keys are absent.
3. **Browser Mic Safety (`isSecureContext`) & Zero CDNs:**
   - Guard all microphone code cleanly behind `window.isSecureContext && navigator.mediaDevices?.getUserMedia && typeof AudioWorkletNode !== 'undefined'`. Remote HTTP Docker graders (`http://172.x.x.x:3000`) MUST NOT throw uncaught console errors.
   - Inside `AudioWorkletNode`, explicitly downsample native hardware `Float32Array` (`44.1/48 kHz`) to `16 kHz mono Int16 PCM` (never use banned `Web Speech API` / `SpeechRecognition`).
   - Bundle **100% self-hosted frontend assets** inside Vite build (`0` external Google Fonts, `0` unpkg/jsDelivr, `0` remote ONNX/WASM fetches).
   - Ship **3 bundled realistic noisy Hinglish industrial `.wav` clips** for 1-click headless/keyless testing.
4. **Deterministic Hinglish Spec Parser (`>= 25` Pytest Cases):** Handle arbitrary word order, `nahi`/`cancel` self-corrections (`"500 nahi 800 meter"`, `"Sch 40 nahi Sch 80"`), Indian numerals (`hazar`/`k`, `lakh`/`L`, `ton`/`MT`), ASTM A312 pipe weights (`(OD - WT) * WT * 0.02491`: `1" Sch40 = 2.50`, `2" Sch40 = 5.44`, `3" Sch40 = 10.25 kg/m` & `6m` lengths), HSN/GST slabs (`7304/7306/7307/8544 = 18%`, `4819 boxes = 5%`), `GST extra vs inclusive`, fuzzy cluster freight (`Bhiwandi`, `Chakan`, `Peenya`), and rate-update intents (`"SS 304 rate update 255"`).
5. **Cold-Start Ingestion = `Paste Raw IndiaMART / WhatsApp RFQ` + Voice Rate Updates:** Do not ask judges to upload empty spreadsheets. Auto-seed `~160` SKUs on startup (including intentional `>7d` stale alloy entries) and make Raw RFQ Paste + live cost updates primary.
6. **Zero-Leak Margin Vault Masking (`pytest` Enforced):** Separate Pydantic serializers strictly (`DeskQuotePrivate` vs `BuyerQuotePublic`). **NEVER** expose `factory_cost_inr`, `supplier_vendor`, `margin_pct`, `floor_margin_pct`, or `rate_age_days` in Buyer API JSON, Printable Quotations (`EST/QUO`), `wa.me` share text, or Tally CSV. Enforce with automated leak tests.
7. **Desktop-Native Wispr Flow Desk + `100`-Term Verified Pack:** Target SME inside-sales teams (`2–10` reps on Windows PCs across IndiaMART/Excel/WhatsApp Web — zero Android GPay Accessibility conflict). Ship cursor-ready Quote Command Bar (`<textarea>`), downloadable **exact `100`-term Indian Alloy/Schedule/HSN/Cluster Wispr Dictionary Pack**, and **`Generic ASR vs. Wispr Dictionary`** accuracy comparison proof.
8. **`AMBER_MARGIN_GUARD` Dispatch Lock (`HTTP 409`):** Block `POST /api/quotes/{id}/dispatch` (`409 Conflict`) whenever `rate_age_days > 7`, `net_margin_pct < floor_margin_pct`, or `qty < moq` until resolved via inline rate refresh or explicit Manager Override.
9. **Strict Scope Cuts:** **NO** multi-vertical retail/real-estate/used-car switchers, **NO** `.ics` calendar export, **NO** `1,000`-term padded dictionaries, **NO** live Meta WABA or IndiaMART webhooks, **NO** login/auth gates blocking `:3000`, and **NEVER** label quotes as `"Tax Invoice"` or `"Khata"` (`Commercial Quotation EST/QUO` only).
10. **Verified Unit Economics Everywhere:** Quote strictly **`~₹250–₹400/month` per active sales rep** blended ASR COGS (`~₹750–₹1,600/desk/month` for `3–5` reps) vs **`₹2,500–₹5,000/month` desk SaaS pricing** (`~65–75%` gross margin), backed by explicit fallback chain: **`Sarvam -> Deepgram -> Groq Whisper -> Local Deterministic Engine`**.

---

## 3. Useful Local Skills for Building `BhaavBol` (Read `SKILL.md` Before Each Layer)

Before implementing each subsystem, read and follow the matching installed skill specification in `C:\Users\sagar\.gemini\config\skills\`:

### Frontend Design, Craft & Testing (`frontend/`)
- **`frontend-design`** (`C:\Users\sagar\.gemini\config\skills\frontend-design\SKILL.md`): Reject generic SaaS-card bloat, repetitive tracked uppercase eyebrows, and template slop; build an unmistakable high-trust industrial quote desk identity with both Light and Dark mode cleanly tuned, disciplined visual hierarchy, plain active verbs, and self-critique via real screenshots.
- **`make-interfaces-feel-better`** (`C:\Users\sagar\.gemini\config\skills\make-interfaces-feel-better\SKILL.md`): Enforce concentric radii (`outer radius = inner radius + padding`), optical button/icon alignment, crisp hairline borders over heavy diffuse shadows, clean tabular figures (`tabular-nums`) for weights/INR/margins, and responsive focus/disabled/hover polish across desktop & narrow viewports.
- **`react-patterns`** (`C:\Users\sagar\.gemini\config\skills\react-patterns\SKILL.md`): Keep render a pure function of props/state (derive computed totals/totals preview during render—never duplicate derived state into `useEffect`), use clean accessibility-first composition and typed component boundaries.
- **`react-testing`** (`C:\Users\sagar\.gemini\config\skills\react-testing\SKILL.md`): Test user-visible behavior via accessible queries (`role`, `label`, visible states, disabled dispatch lock on Amber guard) in Vitest + RTL alongside Playwright browser verification.
- **`vite-patterns`** (`C:\Users\sagar\.gemini\config\skills\vite-patterns\SKILL.md`): Configure clean `/api` proxy for dev mode, zero external CDN dependencies, clean production asset chunking inside `frontend/dist`, and zero secret `VITE_*` leaks.

### Backend Architecture, APIs, Error Handling & Tests (`backend/`)
- **`fastapi-patterns`** (`C:\Users\sagar\.gemini\config\skills\fastapi-patterns\SKILL.md`): Use clean FastAPI lifespan startup (initializing/seeding SQLite idempotently), strict Pydantic v2 request/response schema separation (`DeskQuotePrivate` vs `BuyerQuotePublic`), service-layer separation, and `TestClient`/`httpx` async API tests.
- **`python-patterns`** (`C:\Users\sagar\.gemini\config\skills\python-patterns\SKILL.md`): Write idiomatic PEP-8 typed Python 3.12+ with clear docstrings, shallow nesting, early returns, and deterministic dataclasses/pure functions for parser and weight/GST math.
- **`python-testing`** (`C:\Users\sagar\.gemini\config\skills\python-testing\SKILL.md`): Follow red-green-refactor TDD (`pytest`) with parametrized test matrices (`>= 25` parser specs, privacy zero-leak tests, `409` margin-guard lock tests, keyless API tests).
- **`api-design`** (`C:\Users\sagar\.gemini\config\skills\api-design\SKILL.md`): Keep clean REST resource naming (`/api/status`, `/api/catalog`, `/api/quotes/evaluate`, `/api/quotes/{id}/dispatch`, `/api/quotes/{id}/export/{fmt}`, `/api/wispr/dictionary.json`, `/api/asr/transcribe`), proper status codes (`200`, `400/422`, `409 Conflict`), and uniform JSON shapes.
- **`error-handling`** (`C:\Users\sagar\.gemini\config\skills\error-handling\SKILL.md`): Fail fast on invalid domain transitions (`AMBER_LOCKED` -> explicit `409` JSON error payload), use typed domain exceptions, never swallow audio/mic or ASR errors silently, and keep circuit-breaker failover (`Sarvam -> Deepgram -> Groq -> Local`) clean and transparent.

---

## 4. Mandatory Verification Commands Before Every Push

```powershell
# 1. Verify no .env or secrets tracked & zero external CDN URLs in frontend
git ls-files --error-unmatch .env 2>$null
git grep -nE "(SARVAM_API_KEY|DEEPGRAM_API_KEY|GROQ_API_KEY|OPENAI_API_KEY)=[A-Za-z0-9._-]{8,}" -- ":!.env.example" ":!*.md"
git grep -nE "(SpeechRecognition|webkitSpeechRecognition|fonts\.googleapis\.com|cdn\.jsdelivr\.net|unpkg\.com)" -- "frontend/index.html" "frontend/src"

# 2. Run backend tests (>= 25 parser tests + privacy + margin guard + keyless API)
pytest -v backend/tests

# 3. Verify frontend typecheck, tests & production build
cd frontend; npx tsc --noEmit; npx vitest run; npm run build; cd ..

# 4. Verify fresh keyless Docker boot on port 3000 without .env
docker compose up --build -d
Invoke-WebRequest -UseBasicParsing http://localhost:3000/ | Select-Object StatusCode
Invoke-RestMethod http://localhost:3000/api/status
```
