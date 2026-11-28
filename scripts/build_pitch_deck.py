"""Generate a crisp 10-slide text-first selectable PDF Pitch Deck for BhaavBol."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUT_HTML = ROOT / "docs" / "go-to-market" / "bhaavbol-pitch-deck.html"
OUT_PDF = ROOT / "docs" / "go-to-market" / "bhaavbol-pitch-deck.pdf"


DECK_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>BhaavBol — Pitch Deck (India Runs on Voice | Scaler x Wispr Flow)</title>
<style>
  @page {
    size: 1280px 720px;
    margin: 0;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    color: #151c24;
    background: #f7f9fb;
  }
  .slide {
    width: 1280px;
    height: 720px;
    padding: 48px 56px;
    background: #ffffff;
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border-bottom: 1px solid #d2dce8;
  }
  .slide:last-child { page-break-after: auto; }
  .slide-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 14px;
    border-bottom: 2px solid #dbe7ff;
    font-size: 14px;
    font-weight: 700;
    color: #1d4ed8;
  }
  .slide-num { color: #4b5867; font-variant-numeric: tabular-nums; }
  h1 {
    margin: 18px 0 12px;
    font-size: 38px;
    line-height: 1.15;
    letter-spacing: -0.02em;
    color: #151c24;
  }
  h2 {
    margin: 10px 0 8px;
    font-size: 30px;
    line-height: 1.2;
    letter-spacing: -0.015em;
    color: #151c24;
  }
  .lead {
    font-size: 20px;
    line-height: 1.45;
    color: #364352;
    margin: 0 0 18px;
  }
  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    margin-top: 10px;
  }
  .grid-3 {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 20px;
    margin-top: 12px;
  }
  .panel {
    background: #f0f4f8;
    border: 1px solid #cfd8e3;
    border-radius: 20px;
    padding: 20px 22px;
  }
  .panel-primary {
    background: #dbe7ff;
    border-color: #93b4ff;
    color: #0a296b;
  }
  .panel-amber {
    background: #fef3c7;
    border-color: #d97706;
    color: #78350f;
  }
  .panel-teal {
    background: #ccfbf1;
    border-color: #0f766e;
    color: #064e3b;
  }
  .panel h3 {
    margin: 0 0 8px;
    font-size: 18px;
    font-weight: 700;
  }
  p, li {
    font-size: 16.5px;
    line-height: 1.45;
    margin: 6px 0;
  }
  ul { padding-left: 20px; margin: 6px 0; }
  table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 10px;
    font-size: 15px;
  }
  th, td {
    text-align: left;
    padding: 10px 12px;
    border-bottom: 1px solid #cfd8e3;
  }
  th {
    background: #e8eef5;
    font-weight: 700;
  }
  code {
    font-family: 'Cascadia Mono', Consolas, monospace;
    background: rgba(29, 78, 216, 0.08);
    padding: 2px 6px;
    border-radius: 6px;
    font-size: 15px;
  }
  .slide-foot {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    color: #4b5867;
    padding-top: 12px;
    border-top: 1px solid #e8eef5;
  }
</style>
</head>
<body>

<section class="slide">
  <div class="slide-top"><span>BhaavBol · India Runs on Voice (Scaler x Wispr Flow)</span><span class="slide-num">01 / 10</span></div>
  <div>
    <h1>BhaavBol: Voice-First B2B RFQ-to-Quote Desk</h1>
    <p class="lead">The first 2 suppliers to quote accurately win the order on IndiaMART. We shrink industrial quotation turnaround from 25 minutes to under 15 seconds — without leaking factory margins.</p>
    <div class="grid-3">
      <div class="panel panel-primary">
        <h3>Target User</h3>
        <p>200,000+ paying SME manufacturers and industrial distributors (steel pipes, flanges, cables, packaging) on IndiaMART / TradeIndia.</p>
      </div>
      <div class="panel panel-teal">
        <h3>Desktop-Native Voice</h3>
        <p>Built for 2–10 rep Windows inside-sales desks juggling IndiaMART, Excel rate matrices, Tally, and WhatsApp Web alongside Wispr Flow Pro.</p>
      </div>
      <div class="panel panel-amber">
        <h3>AMBER_MARGIN_GUARD</h3>
        <p>Hard HTTP 409 lock blocks buyer dispatch whenever alloy sheets are >7 days stale, margin breaches floor, or qty is below MOQ.</p>
      </div>
    </div>
  </div>
  <div class="slide-foot"><span>Theme: Livelihoods and small business · Basis: A new idea</span><span>Single Docker Boot: http://localhost:3000</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Problem · Lost Orders &amp; Volatile Raw Material Bleed</span><span class="slide-num">02 / 10</span></div>
  <div>
    <h2>Why 25-Minute Manual Excel Quoting Loses Rs 50K–Rs 10L Deals</h2>
    <div class="grid-2">
      <div class="panel">
        <h3>Speed-to-Quote Wins IndiaMART</h3>
        <ul>
          <li>BuyLeads broadcast simultaneously to competing industrial suppliers across Bhiwandi, Chakan, Peenya, Vapi, and Faridabad.</li>
          <li>Buyers shortlist the first 1–2 vendors replying within 1–5 minutes with complete weights, mill lengths, freight, and GST clarity.</li>
          <li>Inside-sales reps lose deals while flipping across multi-tab Excel rate sheets and calculating pipe kg-per-meter math manually.</li>
        </ul>
      </div>
      <div class="panel panel-amber">
        <h3>Real Hinglish Chaos Causes Margin Leaks</h3>
        <p><code>"SS 304 pipe chahiye 2 inch Sch 40, 500 nahi 800 meter, Bhiwandi delivery, 18% GST inclusive"</code></p>
        <ul>
          <li>Mid-sentence change (500 to 800m = 4,352.0 kg / 134 x 6m lengths) leads to dangerous quoting mistakes.</li>
          <li>Weekly LME nickel/copper swings wipe out 10–12% margins if a rep accidentally quotes from a 12-day-old cost sheet.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="slide-foot"><span>Verified ASTM A312 0.02491 pipe formula · 18% vs 5% (HSN 4819) GST slabs</span><span>Problem Statement</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Solution · Hinglish Voice -> Verified Engineering Quote</span><span class="slide-num">03 / 10</span></div>
  <div>
    <h2>Four Tight Loops Inside One Keyless Desk Workbench</h2>
    <div class="grid-2">
      <div class="panel">
        <h3>1. Deterministic Hinglish &amp; Self-Correction Parser</h3>
        <p>Resolves arbitrary phrasing, <code>nahi/cancel</code> corrections across quantities/grades/schedules/cities, Indian numerals (<code>hazar</code>, <code>lakh</code>, <code>ton</code>, <code>dedh</code>), and <code>50nb</code> dimensions in under 15 ms with zero LLM dependency.</p>
      </div>
      <div class="panel">
        <h3>2. Real Engineering Weight &amp; Tax Engine</h3>
        <p>Converts <code>meter <-> kg</code> using ASTM A312 / IS 1239 weights, computes 6m standard mill bundles, adds FTL/LTL corridor freight, and separates pre-GST taxable revenue under Extra vs Inclusive GST.</p>
      </div>
      <div class="panel panel-amber">
        <h3>3. AMBER_MARGIN_GUARD (HTTP 409 Lock)</h3>
        <p>Flags stale (>7d) copper/stainless rates, below-floor discounts, and sub-MOQ orders BEFORE dispatch — resolved in one spoken command: <code>"copper cable cost 805 kar do"</code>.</p>
      </div>
      <div class="panel panel-teal">
        <h3>4. Dual-View Vault Masking (Zero Leakage)</h3>
        <p><code>BuyerQuotePublic</code> strips factory cost, mill vendor name, and floor margins from every API response, Formal Quotation card, WhatsApp <code>wa.me</code> message, and Tally CSV.</p>
      </div>
    </div>
  </div>
  <div class="slide-foot"><span>Keyless Mode Default: SQLite FTS5 + Deterministic Engine</span><span>Architecture &amp; Flow</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Target Customer &amp; Indian Market Ground Truth</span><span class="slide-num">04 / 10</span></div>
  <div>
    <h2>200,000+ SME Suppliers Already Paying Rs 30K–Rs 3L/Year for Leads</h2>
    <table>
      <thead>
        <tr><th>Segment Metric</th><th>Validated Ground Reality</th><th>Why It Matters for Adoption</th></tr>
      </thead>
      <tbody>
        <tr><td>Active Paid Supply Base</td><td>200,000+ IndiaMART / TradeIndia SMEs spending Rs 30k–Rs 3L/yr</td><td>Proven willingness-to-pay on speed-to-lead conversion</td></tr>
        <tr><td>Primary Order Verticals</td><td>SS/MS Pipes (HSN 7304/7306), Flanges (7307), Cables (8544), Packaging (4819)</td><td>Standardized SKUs with painful unit conversions and stale metal costs</td></tr>
        <tr><td>Industrial Desk Surface</td><td>2–10 inside-sales coordinators sitting full-time on Windows PCs</td><td>Zero conflict with mobile Android UPI Accessibility restrictions</td></tr>
        <tr><td>Average Ticket &amp; Payback</td><td>Rs 50,000 to Rs 10,00,000 per PO across Bhiwandi, Chakan, Peenya, Vapi</td><td>Closing just 1 extra BuyLead pays for years of BhaavBol SaaS</td></tr>
      </tbody>
    </table>
  </div>
  <div class="slide-foot"><span>Verified HSN 4819 Packaging 5% GST prevents 13% over-quoting errors</span><span>Market Analysis</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Voice-First &amp; Desktop Wispr Flow Integration</span><span class="slide-num">05 / 10</span></div>
  <div>
    <h2>Why Wispr Flow Pro on Windows Desks Fits Naturally</h2>
    <div class="grid-2">
      <div class="panel">
        <h3>Generic Speech Fails Industrial Indian Specs</h3>
        <p>Standard ASR transcribes Hinglish alloy specs as nonsense:</p>
        <p><code>"as as 3 not 4 pipe shedule forty 500 not 800 metre bhivandi delivery"</code></p>
        <p>Wrong schedule, missed alloy grade, failed catalog lookup.</p>
      </div>
      <div class="panel panel-primary">
        <h3>BhaavBol 100-Term Pack + Quote Command Bar</h3>
        <ul>
          <li>Exports exact 100 verified terms (<code>SS 304</code>, <code>ASTM A312</code>, <code>Sch 40</code>, <code>50 NB</code>, <code>HSN 7306</code>, <code>Bhiwandi</code>, <code>GST inclusive</code>) + Command Mode snippets (<code>/rfq</code>, <code>/rate-update</code>).</li>
          <li>Paired with 3 self-hosted <code>16 kHz PCM</code> WAV fixtures and <code>isSecureContext</code>-guarded <code>AudioWorkletNode</code> live mic downsampling.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="slide-foot"><span>Zero SpeechRecognition calls · Zero CDN dependencies</span><span>Voice-First Architecture</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Differentiation &amp; Competitive Moat</span><span class="slide-num">06 / 10</span></div>
  <div>
    <h2>Why WhatsApp Chatbots, Generic ERPs &amp; Retail Khata Lose Here</h2>
    <table>
      <thead>
        <tr><th>Alternative</th><th>What They Do Today</th><th>Structural Gap Owned by BhaavBol</th></tr>
      </thead>
      <tbody>
        <tr><td>WhatsApp Auto-Responders (AiSensy / BotReply / TailorTalk)</td><td>Send scripted "share specs" greetings or AI calls via webhooks.</td><td>Zero access to private supplier cost sheets; factories refuse uploading margins to portals.</td></tr>
        <tr><td>Accounting ERPs (Tally Prime / Marg / Excel)</td><td>Post-order GST invoicing and statutory ledgers after deals close.</td><td>15–25 min multi-screen forms fail the 5-minute BuyLead race; zero Hinglish self-correction parser.</td></tr>
        <tr><td>Kirana Udhaar Voice Apps</td><td>Consumer micro-retail credit tracking on smartphones.</td><td>Low WTP, high churn, zero ASTM density math or stale raw-material margin guards.</td></tr>
      </tbody>
    </table>
  </div>
  <div class="slide-foot"><span>Supplier-owned SQLite Cost Vault stays completely on the desk container</span><span>Defensibility</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Engineering Proof &amp; HackOS Technical Compliance</span><span class="slide-num">07 / 10</span></div>
  <div>
    <h2>Container-Native, Keyless &amp; Verified Across 45 Backend Tests</h2>
    <div class="grid-2">
      <div class="panel">
        <h3>Multi-Stage Single Container (:3000)</h3>
        <ul>
          <li>Root <code>docker-compose.yml</code> builds React/Vite + Python FastAPI + SQLite WAL/FTS5 serving full interactive UI on <code>http://localhost:3000/</code>.</li>
          <li>Boots cleanly with zero <code>.env</code>, seeding 160 verified industrial SKUs + 10 freight corridors automatically.</li>
          <li>100% self-hosted fonts/assets; runs error-free on non-HTTPS remote grading origins.</li>
        </ul>
      </div>
      <div class="panel panel-teal">
        <h3>Audited Test Suite Guarantees</h3>
        <ul>
          <li><strong>30+ Deterministic Parser Cases:</strong> Self-corrections, Indian numerals, unseen phrasings, multi-line RFQ dumps under 40 ms p95.</li>
          <li><strong>HTTP 409 Margin Guard Tests:</strong> Validates stale commodity (>7d), floor margin breach, and sub-MOQ dispatch blocking.</li>
          <li><strong>Privacy Leak Tests:</strong> Verifies zero leakage of cost, supplier vendor, or floor margins across JSON, HTML, WhatsApp, and Tally CSV.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="slide-foot"><span>45 backend pytest cases + TypeScript + Vitest verification passing</span><span>Production Craft</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Dependencies, Risks &amp; Graceful Fallback Architecture</span><span class="slide-num">08 / 10</span></div>
  <div>
    <h2>Explicit Fallback Plan Under API Outages &amp; Budget Caps</h2>
    <table>
      <thead>
        <tr><th>Dependency</th><th>Role</th><th>Risk / Cost Constraint</th><th>Implemented Fallback</th></tr>
      </thead>
      <tbody>
        <tr><td>Sarvam AI (saaras:v4)</td><td>Primary Indic Hinglish ASR</td><td>Rs 100 free credit limit / API timeout / latency spike</td><td>Circuit-breaker degrades seamlessly to Deepgram nova-3 -> Groq Whisper -> Local Deterministic Engine.</td></tr>
        <tr><td>Wispr Flow Desktop Pro</td><td>Primary desktop dictation layer</td><td>Rep lacks Pro subscription or container runs headless</td><td>Wispr Command Bar accepts typed/pasted BuyLeads + 3 bundled 16 kHz WAV clips keep 100% flow alive.</td></tr>
        <tr><td>Browser AudioWorklet Mic</td><td>Optional live speech recording</td><td>Remote HTTP grading (172.x.x.x:3000) blocks getUserMedia</td><td><code>isSecureContext</code> guard skips mic with 0 JS console errors and focuses Paste &amp; WAV clips.</td></tr>
        <tr><td>Raw Metal Cost Volatility</td><td>Copper / Nickel spot swings</td><td>Stale cost sheet wipes out order profitability</td><td><code>AMBER_MARGIN_GUARD</code> forces inline spoken/UI cost refresh when age > 7 days.</td></tr>
      </tbody>
    </table>
  </div>
  <div class="slide-foot"><span>Explicit HackOS Risk &amp; Fallback Coverage</span><span>Reliability Engineering</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Unit Economics &amp; SaaS Pricing Model (Audited COGS)</span><span class="slide-num">09 / 10</span></div>
  <div>
    <h2>Healthy 65%–75% Gross Margin at SME Desk SaaS Pricing</h2>
    <div class="grid-3">
      <div class="panel">
        <h3>Per-Seat Usage</h3>
        <p>40–80 voice / paste RFQs per rep/day (~400–800 voice min/month blended across Sarvam at Rs 0.45–0.49/min &amp; Deepgram at $0.0043–$0.0058/min).</p>
      </div>
      <div class="panel panel-amber">
        <h3>Honest COGS Reality</h3>
        <p><strong>~Rs 250–Rs 400 / rep / month</strong> (~Rs 750–Rs 1,600 / desk / month for 3–5 seats). Deterministic copy-paste parses cost Rs 0.</p>
      </div>
      <div class="panel panel-teal">
        <h3>B2B Desk Economics</h3>
        <p><strong>Rs 2,500–Rs 5,000 / desk / month</strong> subscription yields realistic <strong>~65%–75%</strong> gross margin (5x–10x ACV above retail apps).</p>
      </div>
    </div>
  </div>
  <div class="slide-foot"><span>Zero synthetic Rs 45/mo COGS assumptions · Verified API pricing</span><span>Business Viability</span></div>
</section>

<section class="slide">
  <div class="slide-top"><span>Go-To-Market &amp; Path to Bengaluru Finale</span><span class="slide-num">10 / 10</span></div>
  <div>
    <h2>Industrial Cluster Wedge: Taloja, Bhiwandi &amp; Chakan Desks</h2>
    <div class="grid-2">
      <div class="panel panel-primary">
        <h3>Weeks 1–4: Design Partners</h3>
        <ul>
          <li>Deploy keyless Docker/Desktop desk agent across 15 stainless steel &amp; electrical cable distributors in Mumbai (Taloja/Bhiwandi) and Pune (Chakan).</li>
          <li>Seed each partner's real Excel mill rate matrix directly into the private SQLite Cost Vault via paste or voice command.</li>
          <li>Measure Median Speed-to-Quote reduction (22 min -> &lt;20 sec) and prevented stale-rate leakage.</li>
        </ul>
      </div>
      <div class="panel">
        <h3>Months 2–6: Channel Expansion</h3>
        <ul>
          <li>Bundle industry-specific Wispr Dictionary packs (Pharmaceutical Fittings, Solar EPC Fasteners, Corrugated Packaging).</li>
          <li>One-click Tally Prime XML/CSV quotation sync into dealer billing desks.</li>
          <li>Expand into Peenya (Bengaluru), Vapi (Gujarat), Morbi, and Coimbatore clusters via trade associations.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="slide-foot"><span>Thank you · Try live container: docker compose up -> http://localhost:3000</span><span>BhaavBol Team</span></div>
</section>

</body>
</html>
"""


def _find_browser() -> str | None:
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return c
    return None


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(DECK_HTML, encoding="utf-8")

    browser = _find_browser()
    if not browser:
        raise RuntimeError("Could not find Edge or Chrome executable for HTML->PDF rendering")

    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}",
        OUT_HTML.resolve().as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not OUT_PDF.is_file():
        raise RuntimeError(f"PDF export failed ({proc.returncode}): {proc.stderr}")

    print(f"Generated selectable Pitch Deck PDF ({OUT_PDF.stat().st_size:,} bytes): {OUT_PDF}")


if __name__ == "__main__":
    main()
