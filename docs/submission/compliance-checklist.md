# Submission Readiness & Pre-Submit Verification Checklist: `BhaavBol`

**Event:** India Runs on Voice | Scaler × Wispr Flow (`https://hackos.scaler.com/wispr/`)  
**Target Build Repo:** `C:\Users\sagar\Projects\bhaavbol` *(root `docker-compose.yml` mandatory)*  
**Submission Window:** Closes **`2026-11-30 23:59 IST`** *(One submission only; target complete verification by `20:00 IST` Nov 30)*

---

## 1. Live HackOS Submission Form & Compliance Matrix

| HackOS Field / Requirement | Required Content & Verification Standard | Target Status |
|---|---|---|
| **`Project Name`** | `BhaavBol` | Ready |
| **`This build is`** | `A new idea` *(Round 1 does not affect Round 2 score per live `dashboard.html` FAQ)* | Ready |
| **`Theme`** | `Livelihoods and small business` | Ready |
| **`Code on GitHub` (`repo`)** | • Strictly **Public** on GitHub (verified HTTP 200 logged out).<br>• Root **`docker-compose.yml`** builds & runs on **`ports: - "3000:3000"`**.<br>• Opening `http://localhost:3000/` loads interactive **`BhaavBol`** React UI (not raw API JSON).<br>• Boots **cleanly without `.env` and without any API keys** (`"Cloud ASR/LLM keys not set — Deterministic Local Engine Active"` badge displayed).<br>• `.env.example` contains placeholders only; **zero** `.env` committed.<br>• **`>= 300` lines** of original code written during hackathon window (`git log` atomic history). | Pending Code Build |
| **`YouTube Demo` (`demo`)** | • Public or Unlisted YouTube link, strictly **`<= 180 seconds` (`<= 3:00`)**.<br>• Clear audio + legible zoom showing all 5 core flows (`0:00–2:35` script in `pitch-and-demo.md`). | Pending Recording |
| **`Pitch Deck PDF` (`deck`)** | • **`<= 30` pages** (`10` crisp slides), **selectable text** (*"We read the words in your deck, not the pictures"*).<br>• Explicitly covers Problem/Solution, Target Users + Market (`200k+` IndiaMART SMEs), Dependencies + Cost/Outage Fallbacks (`Sarvam -> Deepgram -> Groq -> Local`), COGS math (`~₹250–₹400/rep`, `~65–75%` margin at `₹2,500–₹5,000/mo` desk), & Cluster Launch Plan. | Pending PDF Export |
| **`Live Link` (`deployed`, Optional)** | Only include if reliably reachable & keyless over HTTPS; skip rather than risking a broken tunnel. | Optional |

---

## 2. Automated Verification Commands (Run After Final Code Edit Inside `C:\Users\sagar\Projects\bhaavbol`)

```powershell
# --- STEP A: Repository Hygiene & Anti-CDN / Anti-Secret Audit ---
if (git ls-files --error-unmatch .env 2>$null) { throw "FAIL: .env is tracked in Git!" }
foreach ($f in @("AGENTS.md","docker-compose.yml","Dockerfile",".env.example","README.md")) {
    if (-not (Test-Path $f)) { throw "FAIL: Missing required root file $f" }
}
$secretHits = git grep -nE "(SARVAM_API_KEY|DEEPGRAM_API_KEY|GROQ_API_KEY|OPENAI_API_KEY|GEMINI_API_KEY)=[A-Za-z0-9._-]{8,}" -- ":!.env.example" ":!*.md"
if ($secretHits) { throw "FAIL: Hardcoded API key found!`n$secretHits" }
$cdnHits = git grep -nE "(SpeechRecognition|webkitSpeechRecognition|fonts\.googleapis\.com|cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com)" -- "frontend/index.html" "frontend/src"
if ($cdnHits) { throw "FAIL: External CDN or banned SpeechRecognition found!`n$cdnHits" }

# --- STEP B: Full Backend Pytest Suite (>=25 parser, privacy leak, 409 lock, keyless API) ---
pytest -v backend/tests

# --- STEP C: Frontend Typecheck, Unit Checks & Self-Hosted Bundle Verify ---
Push-Location frontend
npx tsc --noEmit
npx vitest run
npm run build
Pop-Location

# --- STEP D: Fresh Keyless Container Boot Verification (NO .env present) ---
if (Test-Path ".env") { Rename-Item ".env" ".env.bak.test" }
try {
    docker compose up --build -d
    Start-Sleep -Seconds 6
    $page = Invoke-WebRequest -UseBasicParsing "http://localhost:3000/"
    if ($page.StatusCode -ne 200 -or $page.Content -notmatch "BhaavBol") {
        throw "FAIL: :3000 did not serve interactive BhaavBol UI!"
    }
    $status = Invoke-RestMethod "http://localhost:3000/api/status"
    Write-Output ($status | ConvertTo-Json -Depth 4)
    if ($status.sku_count -lt 150) { throw "FAIL: Expected >= 150 seeded SKUs, got $($status.sku_count)" }
    if ($status.mode -ne "local_deterministic") { throw "FAIL: Keyless mode check mismatch: $($status.mode)" }
} finally {
    docker compose down
    if (Test-Path ".env.bak.test") { Rename-Item ".env.bak.test" ".env" }
}
```

---

## 3. Headless Playwright & Non-Localhost `isSecureContext` Grader Checks
1. **Remote Grader HTTP Origin (`http://127.0.0.1:3000` + mocked `navigator.mediaDevices = undefined` / `isSecureContext = false`):** Verify **0** uncaught console errors, graceful mic-disabled notice rendered, and 3 bundled `.wav` RFQ clips play & parse smoothly.
2. **Offline Network Asset Audit:** Inspect Playwright network log verifying **0** external host requests (`status >= 400` count = `0`, non-`localhost:3000` URL count = `0`).
3. **Dual-View Leak Check:** Capture desktop `1440×900` + mobile `390×844` screenshots verifying Buyer Quote Card / `wa.me` string never renders `factory_cost_inr`, `floor_margin_pct`, or `supplier_vendor`.

---

## 4. Final Pre-Submit Incognito Browser Checklist (`Nov 30 <= 20:00 IST`)
- [ ] **GitHub URL:** Opens cleanly in Incognito Chrome without sign-in; `docker-compose.yml` visible at repo root.
- [ ] **Demo Video URL:** Opens cleanly in Incognito YouTube; length strictly `<= 180s`; clear narration + screen zoom.
- [ ] **Pitch Deck PDF:** Selectable text verified (`Ctrl+A` / copy-paste works across every slide); covers all 4 HackOS prompts explicitly; COGS math consistent (`~₹250–₹400/rep`, `~65–75%` margin at `₹2,500–₹5,000/mo` desk pricing).
- [ ] **HackOS Final Review:** Confirm `This build is = A new idea`, `Theme = Livelihoods and small business`, verify every field before final one-time click.
