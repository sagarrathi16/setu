# Event Intelligence & Rules Report: India Runs on Voice (Scaler × Wispr Flow Hackathon)

**Report Owner:** Lane 1 (`event-intelligence-researcher`)  
**Verification Date:** `2026-11-25` (Current Reference Time: `2026-11-25 22:00 IST`)  
**Target Output:** `research/event-and-rules.md`  
**Verification Standard:** Every non-trivial claim below is tagged `[FACT]`, `[INFERENCE]`, or `[ASSUMPTION]` with source URL and access date (`2026-11-25`). Claims from `_archive_v1/` were treated as untrusted and audited against live primary sources.

---

## 1. Official Identity, URLs, Hosts & Eligibility

| Field | Verified Detail | Tag & Source (`2026-11-25`) |
|---|---|---|
| **Official Title** | **India Runs on Voice \| A Scaler × Wispr Flow hackathon** (Internal/earlier campaign codename: *Build Out Loud* / `BOL`) | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Primary Landing URL** | `https://hackos.scaler.com/wispr/` | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/) |
| **Participant Dashboard URL** | `https://hackos.scaler.com/wispr/dashboard.html` | `[FACT]` [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Public API Endpoints** | `https://hackos.scaler.com/api/hackathons/wispr` and `https://hackos.scaler.com/api/hackathons/wispr/rounds` | `[FACT]` [API: wispr](https://hackos.scaler.com/api/hackathons/wispr), [API: rounds](https://hackos.scaler.com/api/hackathons/wispr/rounds) |
| **Organizers / Hosts** | **Scaler** (`https://www.scaler.com/`) and **Wispr AI / Wispr Flow** (`https://wisprflow.ai/`) | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [PTI / The Wire (Nov 18, 2026)](https://m.thewire.in/article/ptiprnews/scaler-and-wispr-flow-launch-india-runs-on-voice-a-nationwide-hackathon-to-build-voice-first-solutions-for-bharat) |
| **Official Support & Channels** | Discord: `https://discord.gg/ppB3sFzDBV` · Support emails: `wispr.support@scaler.com` (landing page) and `hackathon@scaler.com` (dashboard FAQ) | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Wispr Flow Download & Promo** | Download UTM: `https://wisprflow.ai/downloads?utm_source=scaler&utm_medium=hackathon&utm_campaign=build-out-loud` · Promo Code: **`FLOW4SCALER`** (`https://wisprflow.ai/info/redeem-promo?code=FLOW4SCALER&months=1`) | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Registration Window** | Opens `2026-10-28T18:30:00Z` (`2026-10-29 00:00 IST`) · Closes `2026-11-27T18:29:00Z` (**`2026-11-27 23:59 IST`**) · Free (`approval_required: false`) | `[FACT]` [API: wispr](https://hackos.scaler.com/api/hackathons/wispr), [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/) |
| **Eligibility (Region & Age)** | Students and working professionals **in India, aged 18 or over**; no prior AI or voice experience required. (Note: `/api/hackathons/wispr` FAQ JSON omits the "aged 18 or over" phrase and has `eligibility: {}`, whereas the live landing page FAQ #1 explicitly states "aged 18 or over".) | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [API: wispr](https://hackos.scaler.com/api/hackathons/wispr) |
| **OTP & Account Verification** | Registration and login require a **10-digit Indian `+91` mobile number** verified via **6-digit SMS OTP**, plus an email address matching the **Wispr Flow sign-in email** (`wispr_verified` syncs every 30–60 minutes). | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Team Size** | **1 to 3 members** (`team_min: 1`, `team_max: 3`). Solo or team allowed; lead invites teammates by email, and teammates must accept using the same email they registered with. One team per participant. | `[FACT]` [API: wispr](https://hackos.scaler.com/api/hackathons/wispr), [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Team-Lock Rule (Conflict)** | **Source A (Landing Page FAQ #3 & Rounds API):** `team_lock: "first_submit"` — *"Once you submit anything (including your Round 1 idea), your team is locked and no members can be added or removed. Finalise your team before submitting."* <br>**Source B (Dashboard UI & Wispr API `team_lock_at`):** Dashboard FAQ states *"Team changes stay open until Round 2 starts on 27 Nov"* and `team_lock_at` is `"2026-11-27T18:29:00Z"` (`27 Nov 23:59 IST`). | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [API: rounds](https://hackos.scaler.com/api/hackathons/wispr/rounds), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |

> **[INFERENCE] Operational Rule on Team Lock:** Because `/api/hackathons/wispr/rounds` enforces `team_lock: "first_submit"` in the Round 1 config and FAQ #3 explicitly warns that Round 1 submission locks the roster, **treat first submission in Round 1 as an irreversible team lock**—confirm all 1–3 team members in HackOS before clicking Submit on Activity 1.

---

## 2. Three-Round Structure & Urgent Calendar (Relative to `2026-11-25 22:00 IST`)

### 2.1 Master Calendar & Time Remaining

| Milestone | Official Timestamp (UTC / IST) | Time Delta from `2026-11-25 22:00 IST` | Status & Tag (`2026-11-25`) |
|---|---|---|---|
| **Round 1 Opens (Activity 1: Idea)** | `2026-11-05T08:30:00Z` (`5 Nov 14:00 IST`) | `-20d 08h` (Live) | `[FACT]` [API: rounds](https://hackos.scaler.com/api/hackathons/wispr/rounds) |
| **Activity 2: Prompt Opens** | `2026-11-13` (unlocked after Activity 1 passes) | `-12d` (Live) | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Activity 3: Impact Opens** | `2026-11-20` (unlocked after Activity 2 passes) | `-5d` (Live) | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Online Masterclass (YouTube Live)** | `2026-11-25T20:00:00+05:30` (`25 Nov, 8:00–10:00 PM IST`) | **`0h` (Just concluding right now)** | `[FACT]` [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html), [YouTube Live](https://youtube.com/live/zcuAyQ0ZbEg?feature=share) |
| **Round 1 Closes (Hard Cutoff)** | `2026-11-26T18:30:00Z` (`26 Nov 23:59 IST` / `27 Nov 00:00 IST`; `grace_seconds: 120`) | **`+26 hours`** (**URGENT**) | `[FACT]` [API: rounds](https://hackos.scaler.com/api/hackathons/wispr/rounds), [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [PTI / The Wire](https://m.thewire.in/article/ptiprnews/scaler-and-wispr-flow-launch-india-runs-on-voice-a-nationwide-hackathon-to-build-voice-first-solutions-for-bharat) |
| **Registration Closes** | `2026-11-27T18:29:00Z` (`27 Nov 23:59 IST`) | **`+49h 59m`** | `[FACT]` [API: wispr](https://hackos.scaler.com/api/hackathons/wispr), [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/) |
| **Round 2 Opens (Common Problem Statement Live)** | `2026-11-27` (`27 Nov 00:00 IST` in dashboard JS fallback `Date.UTC(2026,10,26,18,30)`) | **`+26 hours`** | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Round 2 Build Submission Closes** | `2026-11-29` (`29 Nov 23:59 IST` in dashboard JS fallback `Date.UTC(2026,10,29,18,29)`) | **`+4d 01h 59m`** | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) |
| **Round 2 Shortlist Announced** | `2026-12-02` (Top 1,000 teams) | **`+6d 02h`** | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html), [PTI / The Wire](https://m.thewire.in/article/ptiprnews/scaler-and-wispr-flow-launch-india-runs-on-voice-a-nationwide-hackathon-to-build-voice-first-solutions-for-bharat) |
| **Round 3 On-Campus Finale** | `2026-12-13` (Scaler Campus, Bengaluru) | **`+17d 02h`** | `[FACT]` [hackos.scaler.com/wispr/](https://hackos.scaler.com/wispr/), [PTI / The Wire](https://m.thewire.in/article/ptiprnews/scaler-and-wispr-flow-launch-india-runs-on-voice-a-nationwide-hackathon-to-build-voice-first-solutions-for-bharat) |

> **[INFERENCE] Deadline Anomaly Note:** The static HTML fallback in `dashboard.html` displays `"27 Nov"` for Round 1 close (`Date.UTC(2026,10,27,18,29)`), whereas the live `/api/hackathons/wispr/rounds` endpoint sets `closes_at: "2026-11-26T18:30:00Z"` (`2026-11-27 00:00 IST`) and `instructions_md` explicitly states: **"Complete all three by 26 Nov, 11:59 PM to take part in Round 2"**. Both the landing page and PTI Nov 18 press release confirm **26 Nov** as Round 1's closing date. Plan all Round 1 submissions for **before `2026-11-26 23:59 IST`**.

---

### 2.2 Round 1: Warm-up (`5 Nov – 26 Nov 2026`, Online)

- **Progression Mechanics:** Three sequential activities (**Idea → Prompt → Impact**). Each activity unlocks only after the prior activity passes an automated quality check (`[FACT]`, `dashboard.html` & `/api/hackathons/wispr/rounds`, `2026-11-25`). All three must pass by the cutoff to enter Round 2 (`[FACT]`, `dashboard.html`, `2026-11-25`).
- **Activity Breakdown (from `dashboard.html` JS):**
  1. **Activity 1 — Idea Submission** (opened 5 Nov): **0 points** (pass/fail quality check; max **500 words**). Must describe (a) one specific everyday task in India done by typing/tapping/forms, (b) who does it and where they get stuck, (c) step-by-step voice-first version, and (d) why voice works better. Automated check rejects gibberish, duplication, copied questions, and off-topic answers (`[FACT]`, `dashboard.html`, `2026-11-25`).
  2. **Activity 2 — Prompt Submission** (opened 13 Nov): **50 points** (max **1,000 words**). Turn Activity 1 idea into a detailed, buildable prompt for an AI coding tool covering target users, core user journey, screens, voice interactions, languages/accents, ambient noise, low connectivity, and error states. Rubric: *Theme fit 25%, Prompt completeness 25%, Clarity & specificity 20%, Buildability 15%, Originality 15%* (`[FACT]`, `dashboard.html`, `2026-11-25`).
  3. **Activity 3 — Impact Submission** (opened 20 Nov): **25 points** (max **1,000 words**). Describe real-world impact across India if widely adopted, with before-and-after examples and adoption barriers + mitigations. Rubric: *Theme fit 25%, Impact 25%, Specificity & reasoning 20%, Adoption feasibility 15%, Originality 15%* (`[FACT]`, `dashboard.html`, `2026-11-25`).
- **Round 1 Scoring & Weight:** Activities 2 + 3 sum to **75 points**, scaled to **10 points (10% weight)** of the final Round 2 score (`final_weight: "0.10"`, `Final score = 90% build + 10% R1 score`) (`[FACT]`, `/api/hackathons/wispr/rounds` & `dashboard.html`, `2026-11-25`).
- **Unlocking Round 1 & 1-Month Wispr Flow Pro:**
  - Dashboard onboarding states: *"R1 will be unlocked only when you download and sign up on Wispr Flow"* using the **same email ID** registered on HackOS (or updated via dashboard email settings; syncs every 30–60 min) (`[FACT]`, `dashboard.html`, `2026-11-25`).
  - Promo code **`FLOW4SCALER`** redeems **1 month of Wispr Flow Pro free** (`https://wisprflow.ai/info/redeem-promo?code=FLOW4SCALER&months=1`) (`[FACT]`, `dashboard.html`, `2026-11-25`).
  - **R1 Top-10 Prize Gate:** Dashboard JS states *"R1 prizes require a verified Wispr sign-up... Sign up before submitting Activity 3 to be eligible for R1 prizes"* (`[FACT]`, `dashboard.html`, `2026-11-25`).
- **Exact 5 Round 1 Themes / Tracks** (`[FACT]`, `https://hackos.scaler.com/wispr/`, `2026-11-25`):
  1. **Civic services** — e.g., Voice-based grievance filing (Bengaluru brief: Kannada + English pothole complaint without long forms).
  2. **Healthcare** — e.g., Symptom intake in regional languages (Madurai brief: Tamil + English symptom intake -> English doctor summary).
  3. **Education** — e.g., Spoken quizzes in a student's own language (Patna brief: Hindi + Bhojpuri spoken school quizzes).
  4. **Small business** — e.g., Voice bookkeeping for shopkeepers (Indore brief: Hindi + English kirana *udhaar*/credit voice ledger).
  5. **Everyday access** — e.g., Hands-free apps for older users & people with disabilities (Kolkata brief: Bengali + English cab booking / bill pay).

### 2.3 Round 2: The Build (`27 Nov – 29 Nov 2026`, Online) & Masterclass

- **Masterclass (`2026-11-25`, 20:00–22:00 IST):** Live YouTube session *"From idea to prototype"* with **Rahul Mathur** (Founder-turned-VC at DeVC) at `https://youtube.com/live/zcuAyQ0ZbEg?feature=share` (15m idea evaluation + 60m live voice build + 15m prototype testing + Q&A; strongly recommended, optional) (`[FACT]`, `dashboard.html`, `2026-11-25`).
- **Common Problem Statement vs. Round 1 Open-Ended Exploration (Critical Tension):**
  - **Landing Page & FAQ #4 & PTI Press Release:** Explicitly state *"One problem statement for everyone, rooted in a real Indian need"* and *"In Round 2, everyone gets the same problem statement on 27 Nov"* (`[FACT]`, `hackos.scaler.com/wispr/`, `thewire.in`, `2026-11-25`).
  - **Dashboard JS (`dash_script_3.js`):** Currently reads *"Build a working voice-first product for India. Extend your R1 idea or start a new one"* with a radio choice (`An extension of my Round 1 idea` vs `A new idea`) (`[FACT]`, `dashboard.html`, `2026-11-25`).
  - **`[INFERENCE]`:** Either the universal Round 2 prompt released on `27 Nov` will frame a unifying national requirement/constraint adaptable to Round 1 concepts, OR the dashboard JS still carries prototype placeholder wording until Round 2 goes live. Do **not** over-commit Round 1 architecture to a single narrow vertical before seeing the `27 Nov` Round 2 problem statement.
- **Round 2 Evaluation Rubric (in `dashboard.html` JS):**
  - **Voice-first experience:** `30%`
  - **India relevance:** `25%`
  - **Working product:** `25%`
  - **Originality:** `20%`
  - **Pipeline:** AI screens pain point, impact, and 3-minute recording first; judges score the build; `Final score = 90% Build score + 10% Round 1 score` (`[FACT]`, `dashboard.html`, `2026-11-25`).

### 2.4 Shortlist (`2 Dec`) & Round 3: On-Campus Finale (`13 Dec 2026`, Bengaluru)

- **Shortlist (`2026-12-02`):** **Top 1,000 teams** advance from Round 2 to the on-campus finale (`[FACT]`, `dashboard.html`: `"R2 results · Top 1,000"`, `"You are in the top 1,000"`; confirmed by [PTI / The Wire (Nov 18, 2026)](https://m.thewire.in/article/ptiprnews/scaler-and-wispr-flow-launch-india-runs-on-voice-a-nationwide-hackathon-to-build-voice-first-solutions-for-bharat): *"The top 1,000 teams will advance to the 24-hour finale on December 13 at Scaler's campus in Bengaluru"*).
- **Round 3 Finale (`2026-12-13`):** In-person **24-hour** build and live demo at **Scaler's Bengaluru campus** before Wispr leadership, AI founders, jury experts, and participating investors (**Nexus Venture Partners** and **Together Fund**) (`[FACT]`, `hackos.scaler.com/wispr/`, `thewire.in`, `2026-11-25`).
- **RSVP & Unknowns:** Dashboard JS notes *"If you decline or miss the RSVP deadline, your place may go to the next ranked participant"* and marks finale check-in timing, awards format, and certificates as `TBD` (`[FACT]`, `dashboard.html`, `2026-11-25`).

---

## 3. Exact Prize Pool (`₹30 Lakhs`), Perks & Discrepancy Resolution

### 3.1 Official Prize Breakdown (`₹30 Lakhs` across 15 Teams)

Verified identically on **`https://hackos.scaler.com/wispr/`**, the **Nov 18, 2026 PTI Press Release (`thewire.in`)**, **`yatslist.com/hackathons.json`**, and **`hack123.henryht.sh`** (`[FACT]`, `2026-11-25`):

| Rank / Tier | Cash Prize (INR) | Total Tier Allocation | Software & Career Perks |
|---|---|---|---|
| **1st Place** | **₹7,00,000** (`₹7 L`) | ₹7,00,000 | 12 months Wispr Flow Pro per member |
| **2nd Place** | **₹5,00,000** (`₹5 L`) | ₹5,00,000 | 12 months Wispr Flow Pro per member |
| **3rd Place** | **₹3,00,000** (`₹3 L`) | ₹3,00,000 | 12 months Wispr Flow Pro per member |
| **4th – 15th Place (12 teams)** | **₹1,25,000** (`₹1.25 L`) per team | ₹15,00,000 | 12 months Wispr Flow Pro per member |
| **Total (Ranks 1–15)** | **₹30,00,000 (`₹30 L`)** | **₹30,00,000** | Exact arithmetic match (`7 + 5 + 3 + 12×1.25 = 30 L`) |

**Additional Official Perks (`[FACT]`, `2026-11-25`):**
- **Sponsored International Trip to Singapore:** Listed on official landing page Rewards (`"A sponsored trip to Singapore"` — exact qualifying ranks/headcount are not specified on the page).
- **Interview Access:** Official landing page lists *"An interview for a role at Wispr"*; PTI press release specifies *"opportunity to interview with both organisations"* (Scaler and Wispr Flow).
- **VC & AI Leader Pitch at Finale:** Pitch live at the Dec 13 Bengaluru finale to AI leaders and investors, including **Nexus Venture Partners** and **Together Fund** (`thewire.in`).
- **Wispr Flow Pro (1 Month Free):** For Round 1 participants via `FLOW4SCALER` (`dashboard.html` & landing page).
- **Round 1 Top-10 Prizes:** Dashboard JS references separate *"Cumulative top-10 results and prize details are to be announced"* for Round 1 (requires Wispr sign-up verified prior to submitting Activity 3) (`dashboard.html`).

### 3.2 Discrepancy Analysis: Official `₹7L/₹5L/₹3L` vs. Community `₹6.4L/₹4.5L/₹2.7L` & Partner Perks (`Bolt`)

1. **Prize Figures (`₹7L/₹5L/₹3L` vs. `₹6.4L/₹4.5L/₹2.7L`):**
   - `[FACT]` Official primary source (`hackos.scaler.com/wispr/`) and PTI press release (`thewire.in`, Nov 18) state **`₹7L / ₹5L / ₹3L`** plus `12 × ₹1.25L`, totaling **`₹30L`**.
   - `[FACT]` A third-party Reddit post on `r/ambitionarena7` (`https://www.reddit.com/r/ambitionarena7/comments/1xspgr0/scaler_wispr_flow_hackathon_2026_india_runs_on/`, surfaced via `search_web`; direct fetch returned HTTP 403) lists **`₹6.4L / ₹4.5L / ₹2.7L`**.
   - `[INFERENCE]` `₹6.4L + ₹4.5L + ₹2.7L + ₹15L = ₹28.6L`, which fails to sum to the advertised `₹30L` pool. Meanwhile, `₹4.5L` is 90% of `₹5L` and `₹2.7L` is 90% of `₹3L` (consistent with an informal 10% TDS/tax-deduction calculation or stale community copy). **Use official `₹7L / ₹5L / ₹3L` as canonical.**
2. **Partner Perks (`Bolt` / `bolt.new`):**
   - `[FACT]` Neither `hackos.scaler.com/wispr/`, `dashboard.html`, `/api/hackathons/wispr`, nor the PTI press release mentions **Bolt (`bolt.new`)**, StackBlitz, or any Bolt credit perk.
   - `[INFERENCE]` References to "Bolt" in search summaries stem either from generic vibe-coding tool commentary or confusion with the hackathon's internal campaign name **`Build Out Loud` (`window.BOL`, `utm_campaign=build-out-loud`)**. Participants *may* freely use any AI coding tool (Cursor, Claude, ChatGPT, etc.) per FAQ #9 (`[FACT]`).

---

## 4. Submission Requirements, Rule Conflicts & Unknowns

### 4.1 Verified Submission Fields & Tooling Rules

- **Permitted Tooling:** Open choice of editor, terminal, and AI tools (`ChatGPT`, `Claude`, `Cursor`, etc.) (`[FACT]`, FAQ #9, `hackos.scaler.com/wispr/`, `2026-11-25`). Language: any Indian language or English; Wispr Flow detects language and code-switching mid-sentence (`[FACT]`, FAQ #8, `2026-11-25`).
- **Round 1 Deliverables (per `dashboard.html` JS):** Three sequential text submissions (Idea <=500 words, Prompt <=1,000 words, Impact <=1,000 words) + verified Wispr Flow sign-in via registered email (`[FACT]`, `2026-11-25`).
- **Round 1 `form_schema` (per `/api/hackathons/wispr/rounds`, `id: 1`):** Public API schema lists `project_name` (text, required), `description` (long_text, required), `github_url` (github_url, required), `video_url` (video_url, required) (`[FACT]`, `2026-11-25`).
- **Round 2 Deliverables (per `dashboard.html` JS):**
  1. Basis (`An extension of my Round 1 idea` vs `A new idea`)
  2. Pain point being solved (`r2Pain`)
  3. Impact in real-world India (`r2Impact`)
  4. **3-minute screen recording** URL showing the core voice-first flow working end to end (`r2Video`)
  5. **GitHub project link** (`r2Repo`, e.g., `https://github.com/your-team/your-project`)
  6. **How you used Wispr Flow to build** (`r2Wispr`)
  *(Note: Submit button disables after `29 Nov` deadline; submissions are final.)* (`[FACT]`, `dashboard.html`, `2026-11-25`).

### 4.2 Critical Conflicts vs. `_archive_v1/`

| Topic | `_archive_v1/` Claim (Untrusted) | Live Verified Truth (`2026-11-25`) |
|---|---|---|
| **Round 1 vs. Round 2 Deliverables** | `_archive_v1/rules-compliance.md` applied `/rounds` `form_schema` (`github_url`, `video_url`) directly to Round 1. | `dashboard.html` splits Round 1 into 3 text activities (Idea/Prompt/Impact) and puts the **3-min recording + GitHub link in Round 2**; however, `/api/hackathons/wispr/rounds` still carries `form_schema` on `id: 1`—must verify inside authenticated dashboard! |
| **Shortlist Size (`2 Dec`)** | `_archive_v1` claimed **"Top 15 teams selected for the Grand Finale"**. | **FALSE.** Official `dashboard.html` (`R2 results · Top 1,000`) and Nov 18 PTI press release state **Top 1,000 teams** advance to the Dec 13 Bengaluru finale; Top 15 is the prize-winning subset. |
| **Judging Panel & Rubric** | `_archive_v1/judges-and-rubric.md` cited unverified judges (Tanay Kothari, Sahaj Garg, Abhimanyu Saxena, Anshuman Singh, Peak XV, Lightspeed, Accel, Blume) and a 30/25/20/15/10% rubric. | Official sources name **Rahul Mathur** (DeVC, Masterclass), **Amar Srivastava** (Scaler), **Nimisha Mehta** (Wispr Flow), and investors **Nexus Venture Partners** & **Together Fund** (`thewire.in`). `dashboard.html` JS defines R2 rubric as **Voice-first 30%, India relevance 25%, Working product 25%, Originality 20%**. |
| **IP & Licensing Rules** | `_archive_v1` claimed MIT/Apache 2.0 retention rules. | **Unverified.** `/wispr/terms` and `/wispr/privacy` currently serve the landing SPA shell (`463,655` bytes) rather than published legal Terms/Privacy documents. |

### 4.3 Rule Unknowns & Gated-Dashboard Risks

1. **Authenticated Round 1 Task Form vs. API `form_schema` `[ASSUMPTION / RISK]`:** Unauthenticated access cannot invoke `/api/hackathons/...` task endpoints without `+91` OTP login. Confirm immediately upon login whether Round 1 submits only the 3 text prompts (`dashboard.html`) or also enforces `/rounds` `form_schema` (`github_url`, `video_url`).
2. **Round 2 Universal Problem Statement `[FACT]`:** Public `/api/hackathons/wispr/rounds` currently returns only Round 1 (`id: 1`). Exact Round 2 problem statement, timezone cutoff confirmation, and whether Round 1 projects can be extended remain gated until `27 Nov 2026`.
3. **Team Member R1 Submission vs. Lead-Only Rule `[FACT]`:** `/api/hackathons/wispr/rounds` states *"Only your team lead can submit"*, while `dashboard.html` JS warns *"Teams use the average R1 score of their final members; every member must complete R1 by the cutoff"*. Clarify on official Discord (`https://discord.gg/ppB3sFzDBV`) whether teammate completion is automatic via team submission or individual.
4. **Prototype Disclaimer in `dashboard.html` `[FACT]`:** `dashboard.html` contains a hidden prototype test drawer (`"Word limits for Activities 2 and 3 are proposed; the Activity 1 minimum, exact cutoff and timezone are TBD... Prize details remain unconfirmed"`), indicating live dashboard copy may still be updated around Round 2 launch.
5. **Travel, Singapore Trip & R1 Top-10 Prize Terms `[FACT]`:** No public terms govern travel/lodging coverage for the 1,000 shortlisted teams traveling to Bengaluru (`13 Dec`), which ranks qualify for the Singapore trip, or exact R1 top-10 prize payouts.
