# Sponsor Technology & Indian Voice-AI Stack Report
**Event:** India Runs on Voice | A Scaler × Wispr Flow Hackathon (`https://hackos.scaler.com/wispr/`)  
**Lane:** Lane 3 (`sponsor-technology-analyst`)  
**Verification Date:** `2026-11-25`  
**Epistemic Labels:** Every substantive claim is tagged `[FACT]`, `[INFERENCE]`, or `[ASSUMPTION]` with direct primary-source URLs verified on `2026-11-25`.

---

## Executive Summary (Anti-Hallucination Verdict)

1. **Does Wispr Flow have a public third-party API/SDK?**  
   - `[FACT]` **Yes, a documented Voice Interface API exists** (`https://api-docs.wisprflow.ai/introduction.md`, OpenAPI 3.1.0 spec at `https://api-docs.wisprflow.ai/openAPI/rest_api_v2.yaml`, portal at `https://platform.wisprflow.ai`), exposing WebSocket (`/api/v1/dash/ws`, `/api/v1/dash/client_ws`), REST (`/api/v1/dash/api`, `/api/v1/dash/client_api`), Warmup (`/api/v1/dash/warmup_dash`), and JWT client-side auth.  
   - `[FACT]` **However, there is NO open self-serve `wisprflow-sdk` package and NO instant self-serve API key.** Per `https://api-docs.wisprflow.ai/quickstart.md` (verified `2026-11-25`): *"Flow API is only available by exclusive access. Your organization must be approved by the Flow team before you can use access the dashboard. Email us at enterprise@wisprflow.ai if you have any questions."* Public API per-minute/per-token pricing is also unpublished (`https://api-docs.wisprflow.ai/usage_billing.md`).  
   - `[FACT]` **Hosted MCP Server is open to users, but read-only for Notetaker only:** `https://api.wisprflow.ai/connect/mcp` uses browser OAuth (no API key) and **only** reads Wispr Notetaker meeting summaries, transcripts, Scratchpad notes, and calendar events; it **cannot** transcribe live audio, write content, or read dictation history (`https://docs.wisprflow.ai/articles/9551372685-connect-an-mcp-client-to-wispr-flow-remote-mcp-server`).  
   - `[INFERENCE]` Because Round 2 runs only **48 hours (`27–29 Nov 2026`)**, teams **must NOT assume** they will get `platform.wisprflow.ai` API key approval unless Wispr explicitly provisions hackathon API keys during Round 2 / the `25 Nov` masterclass (`https://hackos.scaler.com/wispr/dashboard.html`). Architect for **OS-client + Indic ASR hybrid** first, with Wispr WebSocket API as an optional swap-in if keys are granted.

2. **Perks Verification (`Wispr Flow Pro` vs. `Bolt Pro`):**  
   - `[FACT]` **1-month Wispr Flow Pro perk IS verified:** On `https://hackos.scaler.com/wispr/dashboard.html` (verified `2026-11-25`), participants receive promo code **`FLOW4SCALER`** (`https://wisprflow.ai/info/redeem-promo?code=FLOW4SCALER&months=1`). **Card trap:** Wispr's redemption page states *"Wispr will ask for credit-card details before activating the promo. This is required, even though you're not being charged for the extra months."* Also, Round 1 unlocks only after downloading Flow and signing in with the **exact registration email** (detection takes up to **24 hours**).  
   - `[FACT]` **Winners' Flow Pro perk IS verified:** Top 15 teams / Finale winners receive **12 months of Flow Pro per member** (`https://hackos.scaler.com/wispr/`).  
   - `[FACT]` **`Bolt Pro` 1-year perk is NOT listed:** Automated inspection of `https://hackos.scaler.com/wispr/`, `https://hackos.scaler.com/wispr/dashboard.html`, and `https://hackos.scaler.com/api/hackathons/wispr` on `2026-11-25` found **zero** mentions of `Bolt` or `Bolt Pro`. Do not budget Round 2 prototypes assuming free Bolt Pro hosting/tokens from this hackathon.

3. **Best 48-Hour Indian Voice-AI Stack:**  
   - `[INFERENCE]` For genuine Bharat Hinglish and regional-language end-user voice apps (where users cannot install Wispr Flow's desktop/mobile client), **Sarvam AI (`saaras:v4` STT + `bulbul:v4-flash` / `bulbul:v3` TTS)** is the highest-fit primary engine (`mode="codemix"` / `translit` / `transcribe` + up to 50 `keyterms` + 22 Indian languages + ₹100 free signup credits), paired with **Groq `whisper-large-v3-turbo`** or **Deepgram `nova-3` Multilingual ($200 free credits)** as fallback/benchmark engines, and **browser `AudioWorklet` + Silero VAD + RNNoise/DeepFilterNet** (never raw `Web Speech API` or bare `MediaRecorder` blobs for real-time streaming).

---

## 1. Wispr Flow Product & Technical Surface (Verified `2026-11-25`)

### 1.1 Client Platforms, Plans & Word Caps
| Dimension | Verified Details (`2026-11-25`) | Source |
| :--- | :--- | :--- |
| **Supported OS Clients** | `[FACT]` macOS, Windows, iOS, Android (system-wide keyboard/accessibility dictation + floating bubble on Android) | `https://wisprflow.ai/pricing`, `https://docs.wisprflow.ai/articles/5096240724-navigating-the-wispr-flow-app-desktop-ios-and-android` |
| **Pricing Tiers** | `[FACT]` **Free:** \$0/mo; **Pro:** \$15/user/mo (\$12/mo billed annually); **Growth (Dictation only):** \$23/user/mo (\$18/mo annual); **Growth + Notetaker:** \$33/user/mo (\$26/mo annual); **Enterprise:** Custom | `https://wisprflow.ai/pricing` |
| **Free Plan Word Caps** | `[FACT]` Desktop Free: **2,000 words/week** (resets Sunday 12:00 a.m. PT; slows down past limit, hard ceiling ~5,000 words). Mobile Free (Android/iOS shared allowance): **up to 3,000 words/week** on Android (warning at 2,300, slowdown at 2,500, hard block `"No words remaining"` at 3,000; some UI copy still mentions 1,000 words). **Flow Pro** removes all word caps. | `https://docs.wisprflow.ai/articles/4877130308-plans-upgrades-and-word-limits-on-android` |
| **Core ASR Model** | `[FACT]` Proprietary **Canto-2** speech model (10× scale over Canto-1; Entity-GRPO reinforcement learning for ~70% custom-dictionary proper noun accuracy; engineered for **p99 < 700 ms** end-to-end target: <200ms ASR + <200ms LLM cleanup + <200ms network) | `https://baseten.co` / Wispr engineering architecture (`2026-11-25` search); Wispr Flow Help Center |
| **Hackathon Promo Trap** | `[FACT]` Code **`FLOW4SCALER`** gives **1 month Flow Pro free**, but requires **entering a credit card** during redemption (`Settings → Plans and Billing → Add promo code +`). | `https://hackos.scaler.com/wispr/dashboard.html`, `https://wisprflow.ai/info/redeem-promo?code=FLOW4SCALER&months=1` |

### 1.2 Native Client Features & Hidden Traps for Indian Apps
* **Languages & Hinglish (`[FACT]`):** Flow advertises **100+ languages**, **but**:
  1. **Single-language-per-dictation detection:** *"Flow detects one language per dictation, not per word."* (`https://docs.wisprflow.ai/articles/3191899797-use-flow-with-multiple-languages`)
  2. **Only 23 languages can be auto-detected from speech:** Arabic, Cantonese, Chinese (Simplified), Danish, Dutch, English, Finnish, French, German, **Hindi**, Indonesian, Italian, Japanese, Korean, Polish, Portuguese, Russian, Spanish, Swedish, Tagalog, Thai, Turkish, Vietnamese.
  3. **Major Indian languages are NOT auto-detected:** **Tamil, Bengali, Urdu** (and other regional languages) cannot be identified from speech alone—users must **explicitly select only one** non-auto-detected language at a time (`Settings → General → Languages`), or Flow can transcribe the wrong language (`https://docs.wisprflow.ai/articles/3191899797-use-flow-with-multiple-languages`).
  4. **Hinglish requires manual toggle:** *"Select Hinglish explicitly for mixed Hindi-English dictation: Flow does not detect it automatically, and selecting Hindi plus English does not request Latin-script Hindi."* Choosing **Hinglish** replaces **Hindi** (they are mutually exclusive). Android has **no Auto-detect entry** at all (`https://docs.wisprflow.ai/articles/3191899797-use-flow-with-multiple-languages`).
  5. **Styles are English-only:** Writing Styles (`Formal`, `Casual`, `Very Casual`, `Excited`) explicitly apply **in English only** (`https://docs.wisprflow.ai/articles/2368263928-how-to-setup-flow-styles`).
* **Command Mode (Beta) (`[FACT]`):**
  * Available on **Mac (`Fn + Ctrl` / `Cmd + Ctrl + Option`) and Windows (`Ctrl + Win + Alt`)** only (not iOS/Android); requires active paid/trial Pro or Enterprise subscription (`Settings → Experimental`).
  * Hold shortcut while speaking to transform **highlighted text** or draft new text at the cursor; **web searches route to Perplexity** in the default browser. Skips normal dictation formatting and ignores `"press enter"` (`https://docs.wisprflow.ai/articles/4816967992-how-to-use-command-mode`).
* **Snippets & Personal/Shared Dictionary (`[FACT]`):**
  * **Snippets** expand spoken triggers (max **60 chars**) into templates/prompts/JSON/SQL/URLs (max **4,000 chars** including formatting on desktop; bulk import up to **3 MB / 1,000 items**). Available on Free/Pro (`https://docs.wisprflow.ai/articles/5784437944-create-and-use-snippets`).
  * **Dictionary** teaches Flow domain terms/names (max **60 chars** desktop/Android, **59 chars** iOS; free-form/custom prompt requests run *without* dictionary) (`https://docs.wisprflow.ai/articles/4052411709-teach-flow-your-words-with-the-dictionary`).
* **Android UPI / Google Pay Trap (`[FACT]`):**
  * Wispr Flow's official help center documents that **Google Pay / BHIM UPI blocks payments** on some Indian Android phones while Wispr Flow's **Accessibility Service** is enabled (`https://docs.wisprflow.ai/articles/4856480115-google-pay-blocks-a-upi-payment-while-wispr-flow-is-enabled-on-android`). Users must turn off Accessibility (falling back to clipboard copy) to complete UPI payments. **Huge trap** for Small Business / Kirana / Civic payment apps on Android!

### 1.3 Wispr Flow Developer API & MCP Server (Exact Contract)
`[FACT]` Source: `https://api-docs.wisprflow.ai/llms.txt`, `websocket_api.md`, `rest_api.md`, `request_schema.md`, `warm_up_api.md`, `openAPI/rest_api_v2.yaml` (verified `2026-11-25`).

| Surface | Endpoint & Auth | Exact Technical Contract & Limits | Hackathon Viability (`48h`) |
| :--- | :--- | :--- | :--- |
| **Voice Interface WebSocket API (Recommended)** | `wss://platform-api.wisprflow.ai/api/v1/dash/ws?api_key=Bearer%20<KEY>` or `/client_ws?client_key=Bearer%20<JWT>` | • Audio: **base64-encoded single-channel 16-bit (int16) PCM WAV at 16 kHz** (or binary `Encoding: 'msgpack'` header + `byte_encoding: "binary"`).<br>• Flow: `auth` frame (with `language` ISO 639-1 array & `context` object) → uniform-duration `append` packets (with `volumes[]` array matching `packets[]`, `position` offset; **varying chunk durations cause unexpected failures**) → `commit` (`total_packets`).<br>• Context injection: `app.type` (`ai`/`email`/`other`), `dictionary_context[]`, `textbox_contents` (`before_text`, `selected_text`, `after_text`), `screenshot`, `content_text`/`content_html`, `conversation.messages[]`.<br>• Interim responses ~every 30s (`final: false`) + final response. | `[INFERENCE]` **Gated.** Requires approved org on `platform.wisprflow.ai` (`enterprise@wisprflow.ai`). **Do not depend on it unless Wispr grants hackathon keys.** |
| **Voice Interface REST API (Slower)** | `POST https://platform-api.wisprflow.ai/api/v1/dash/api` or `/client_api` (`Bearer` auth) | • Same JSON payload (`audio`, `language`, `context`).<br>• **Hard limits:** Max **25 MB or 6 minutes** of 16kHz PCM16 WAV per request. | `[INFERENCE]` **Gated.** Same org approval barrier. |
| **Warm Up API** | `GET https://platform-api.wisprflow.ai/api/v1/dash/warmup_dash` | • Pre-warms connection/server resources (`{"status": "warmed"}`). | `[INFERENCE]` Only useful if API access is approved. |
| **Hosted MCP Server** | `https://api.wisprflow.ai/connect/mcp` (HTTP transport; browser OAuth—no API key) | • **Read-only** access to **Wispr Notetaker** meeting summaries, transcripts, tasks, Scratchpad notes, calendar events.<br>• Blocked if org/personal HIPAA BAA is active.<br>• **Cannot** access dictation history or trigger speech-to-text. | `[FACT]` **Immediately usable** with Claude/Cursor/ChatGPT/Gemini or any OAuth MCP client—great for meeting/field-note workflows, **not** live app ASR. |

---

## 2. Making Wispr Flow Genuinely Load-Bearing (`G2`) Without Hallucinations

`[FACT]` On `https://hackos.scaler.com/wispr/`, the hackathon explicitly asks for *"tools where voice is the main way in, made for how India lives and works, and built hands-free with Wispr Flow"* (Round 1/2 also evaluates how you *built* with Flow and how voice is the primary interface).

### Option A: Native Wispr Flow OS / Command-Mode / MCP Workflow Integration
* **How it works (`[INFERENCE]`):** Your target user (e.g., clinic doctor, kirana owner on Windows POS, municipal clerk, or accessibility user on macOS/Windows/Android) already operates inside an environment where **Wispr Flow Pro** is installed. Your web/desktop app exposes **cursor-focused structured inputs, slash/voice-triggered Snippets, and Command Mode-friendly text canvases**, OR ingests field/patient/meeting consultations via **`https://api.wisprflow.ai/connect/mcp`** into an agentic backend.
* **Why it is genuinely load-bearing:**
  1. **Zero-ASR-UI friction:** Wispr Flow's OS-level cursor injection (`before_text` / `after_text` context awareness + Canto-2 auto-edit self-corrections) directly populates your app's active forms, SQL/CLI/chat boxes, or POS ledger without building a custom mic recorder.
  2. **Shared Dictionary + Bulk Snippets (up to 1,000 items):** Shipping a downloadable `.json`/importable **Wispr Dictionary + Snippets pack** tailored to your vertical (e.g., 500 Indian generic drug names / ICD symptoms, or kirana SKU/unit terms like *paav*, *ser*, *udhaar*, *khata*, or civic grievance codes) makes Flow's accuracy jump visibly during live demos.
  3. **Command Mode (`Ctrl+Win+Alt` / `Fn+Ctrl`):** Operator highlights a Hinglish draft or patient summary inside your app and uses spoken Command Mode to reformat into formal English/prescription/grievance format.
  4. **MCP Notetaker Pipeline:** Record an offline/live doctor-patient or citizen-clerk consultation in Wispr Notetaker (`5810080970-offline-meeting-recording-in-notetaker`), then pull structured transcripts/action items automatically via `https://api.wisprflow.ai/connect/mcp`.
* **Where Option A breaks (`[FACT]` + `[INFERENCE]`):**
  * End-users must install Wispr Flow and grant OS Accessibility permissions (impossible for a walk-up web visitor, IVR caller, or Android user making Google Pay/BHIM UPI payments simultaneously).
  * Hinglish requires explicit language selection (no auto-detect), and non-auto-detected Indic languages (Tamil, Bengali, etc.) cannot be mixed dynamically across dictations without switching settings.

### Option B: Hybrid Production Indic App + Wispr Flow Dual-Surface / Flow-Inspired Pipeline (Recommended for Round 2)
* **How it works (`[INFERENCE]`):**
  1. **End-User Bharat Surface (Zero-Install Web/Mobile/WhatsApp/Telephony):** Uses **Sarvam `saaras:v4`** (`mode="codemix"` or `translit` + `keyterms`) + **`bulbul:v4-flash`** (or Deepgram `nova-3` / Groq `whisper-large-v3-turbo`) behind an `AudioWorklet` + Silero VAD + noise-suppression frontend so any rural/urban user on a ₹6,000 Android browser or phone call speaks natural Hinglish/regional code-switched speech with zero app install.
  2. **Operator / Caseworker / Builder Surface (Wispr Flow Load-Bearing):**
     * **If Wispr grants hackathon API keys** at the Nov 25 masterclass/Round 2 kickoff: swap the ASR adapter to `wss://platform-api.wisprflow.ai/api/v1/dash/client_ws` for English/Hinglish/auto-edited dictation with `context.textbox_contents` & `context.dictionary_context`.
     * **If no API key is granted in 48h:** Keep Wispr Flow **genuinely load-bearing in two concrete places**:
       - *(a) Operator / Admin Copilot Layer:* The clinic receptionist, kirana accountant, or civic grievance reviewer uses Wispr Flow Pro (with your custom downloadable Dictionary + Snippets + Command Mode + MCP Notetaker sync) as the hands-free triage & audit console inside your web app.
       - *(b) Flow-Architecture Parity in End-User ASR:* Implement Wispr Flow's core UX mechanics—**self-correction auto-edits** (*"500 rupay, nahi 650 likho"* → `650`), **filler removal** (*"um, matlab, woh..."*), **cursor-context preservation**, and **p99 latency budgeting**—via a fast post-ASR LLM cleanup pass (e.g., Groq Llama/Qwen or Sarvam-105B) when using non-Wispr ASR.
  3. **Build-by-Voice Proof (`[FACT]`):** Scaler's site emphasizes *"You build them the same way: by talking, not typing"* (`https://hackos.scaler.com/wispr/`). Document your actual Wispr Flow Pro usage stats, custom coding Snippets, and voice-dictated specs/commits in your Round 2 video & README.

---

## 3. Practical Indian Voice-AI Stack Comparison (`2026-11-25`)

### 3.1 ASR / Speech-to-Speech Providers for Bharat (Hinglish & Indic)

| Provider & Model | Languages & Hinglish Code-Switching | Architecture & Latency | Pricing & Free Quotas (`2026-11-25`) | 48h Hackathon Traps & Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **Sarvam AI `saaras:v4`** (`model="saaras:v4"`) | `[FACT]` **23 languages** (22 scheduled Indian languages + Indian & Global English) + auto-detect (`unknown`). **5 output modes:** `transcribe`, `translate`, `verbatim`, `translit` (Latin/Roman), **`codemix`** (English in English + Indic in native script). Up to **50 `keyterms`** for Indian names/brands. | `[FACT]` REST (≤30 s), Batch (≤2 hr), **WebSocket streaming** (`wss://api.sarvam.ai/speech-to-text/ws`).<br>`[FACT]` Built for 8 kHz telephony + noisy Indic accents (Vistaar+IndicVoices). | `[FACT]` **₹100 free signup credits** (never expire). Pay-as-you-go: **₹0.49/min** (~₹29.40/hr, billed per sec; diarization batch ₹0.59/min).<br>Limits (Pay-as-you-go): **60 req/min REST**, **20 concurrent WS**, **20 req/min Batch**. (`https://docs.sarvam.ai/api/getting-started/pricing.md`) | `[INFERENCE]` **Best primary ASR for India.** ₹100 free = **~204 minutes** of STT (Watch `402 insufficient_quota_error` vs `429`). Keep REST clips ≤30s or use WS! |
| **Sarvam AI TTS `bulbul:v4-flash` / `bulbul:v3`** | `[FACT]` **11 languages** (10 Indian + English); natively handles **code-mixed Hindi-English text** in one pass (`https://docs.sarvam.ai/api/api-guides-tutorials/models/bulbul.md`). 200+ persona voices (`v4-flash`) / 37 speakers (`v3`). | `[FACT]` REST (≤2,500 chars), HTTP streaming (≤3,500 chars), **WebSocket** (≤2,500 chars/msg). Controls: `pace`, `pitch`, `loudness`, `temperature`. | `[FACT]` Pay-as-you-go: **₹2.00 / 1,000 chars** (`bulbul:v4-flash`), **₹3.00 / 1,000 chars** (`bulbul:v3`). Limits: **60 req/min REST/HTTP**, **60 concurrent WS**. | `[INFERENCE]` **Best Indic TTS.** ₹100 shared credit buys up to **50,000 chars** on `v4-flash`—plenty for 48h + Finale if cached! |
| **Deepgram `nova-3` Multilingual** | `[FACT]` **10 languages including Hindi (`hi`) & English** with **real-time mid-sentence code-switching** (`https://deepgram.com/pricing`, Deepgram docs).<br>`[FACT]` **Trap:** Native numeral formatting can have limitations for non-English like Hindi; fewer regional Indic languages than Sarvam (no Tamil/Bengali/Kannada in Nova-3's core 10). | `[FACT]` Native real-time WebSocket streaming (sub-second; Flux adds <300ms end-of-turn detection for voice agents). | `[FACT]` **$200 free credits** on signup (no card, no expiry). Pay-as-you-go Nova-3 Multilingual: **\$0.0092/min** streaming (or promo \$0.0058/min), **\$0.0052/min** batch, billed per second. | `[INFERENCE]` **Best free-credit buffer** (\$200 ≈ **362+ hours** of streaming!) for **Hindi + English** streaming, but weak on non-Hindi regional languages. |
| **Groq `whisper-large-v3` & `whisper-large-v3-turbo`** | `[FACT]` Strong multilingual & Hinglish code-switching out of the box (Whisper distribution), but no native `codemix` vs `translit` mode flags—script can flip unpredictably between Devanagari and Latin without prompting/post-processing. | `[FACT]` REST file/chunk upload on LPU (~180–200× real-time); **no native bidirectional WebSocket streaming** (30s chunk/VAD-segmented turn model). | `[FACT]` `whisper-large-v3`: **\$0.111/hr** (~\$0.00185/min); `whisper-large-v3-turbo`: **\$0.04/hr** (~\$0.00067/min).<br>**Free Plan caps:** **20 RPM, 2,000 RPD, 7,200 ASH (2 hr/hr), 28,800 ASD (8 hr/day)**. (`https://console.groq.com/docs/rate-limits`) | `[INFERENCE]` **Massive quota trap if using tiny VAD chunks!** At **20 RPM**, 5 concurrent demo/judge users sending 1 chunk every 3s = **100 RPM → instant `429`!** Batch/turn-based only, or use single-user pacing. |
| **OpenAI Realtime API (`gpt-realtime-2.1` / `-mini`)** | `[FACT]` Native speech-to-speech; strong conversational Hindi & mid-sentence Hinglish code-switching (`openai.com/api/pricing` search). | `[FACT]` WebRTC / WebSocket native speech-to-speech (sub-second turn-taking; bypasses STT→LLM→TTS cascade). | `[FACT]` `gpt-realtime-2.1`: Audio **\$32/1M in** (\$0.40 cached), **\$64/1M out** (~**\$0.05–\$0.11/min** cached, higher uncached). `gpt-realtime-2.1-mini`: **\$10/1M in**, **\$20/1M out** (~**\$0.02–\$0.05/min**). **No free tier** for Realtime audio; requires funded billing. | `[INFERENCE]` Great demo UX for Hindi/Hinglish conversational agents, but **burns credits fast** if conversation history isn't cached/truncated, and lacks Sarvam's 22-language regional depth. |
| **Browser `Web Speech API` (`SpeechRecognition`)** | `[FACT]` Relies on browser/OS engine (Google Services on Chrome Android). Supports `hi-IN` and `en-IN`, **NOT `hi-Hinglish`**. `hi-IN` forces Devanagari / drops English loanwords; `en-IN` mangles Hindi phonetics (`developer.mozilla.org` / Chrome Android behavior). | `[FACT]` Cloud-dependent on Android by default; **no programmatic way** to force offline Hindi/Hinglish; zero custom dictionary/hotwords. | `[FACT]` Free (browser-native). | `[FACT]` **DO NOT USE as primary ASR.** Fails on Firefox, breaks on Hinglish, fails offline unpredictably, and **locks the Android mic** if used alongside `getUserMedia`/`MediaRecorder`! |

### 3.2 Free/Low-Cost Quota Traps for Round 2 (48h) + Dec 13 Finale
1. **`[FACT]` Sarvam ₹100 Free Credit Ceiling:** At ₹0.49/min STT + ₹2.00/1k chars TTS, a heavy 2-minute voice-agent test turn (~300 TTS chars = ₹0.60, 2 min STT = ₹0.98) costs ~₹1.58 (~63 such sessions total). **Trap:** During Round 2 testing + judge grading (Nov 29–Dec 2), automated tests or leaving a live WebSocket open with silence can drain ₹100 and trigger `402 insufficient_quota_error` right when judges open your deployed URL! **Mitigation:** Pre-cache common Bulbul TTS prompts, gate audio behind client VAD so silence isn't streamed, and top up ₹500–₹1,000 before submission/Finale.
2. **`[FACT]` Groq 20 RPM / 7,200 ASH Free Trap:** Never stream 1–2s chunks to Groq `whisper-large-v3-turbo` from multiple clients; only send completed utterances after VAD end-of-speech, and keep an automatic failover to Deepgram or Sarvam.
3. **`[FACT]` Wispr Flow Free Cap (2,000 words/week desktop, 3,000/week Android):** Teammates who haven't redeemed `FLOW4SCALER` (or lack a credit card for promo activation) will hit soft slowdown at 2,000/2,500 words mid-hackathon (`https://docs.wisprflow.ai/articles/4877130308-plans-upgrades-and-word-limits-on-android`). Verify `FLOW4SCALER` activation on Day 0 (`Nov 26/27`).

---

## 4. Indian Field Realities: SNR, VAD, WebRTC & `MediaRecorder` Quirks

### 4.1 Background Noise (`SNR`), Street Traffic, Fans & VAD Traps
* **`[FACT]` Why Indian Field Audio Breaks Standard VAD:** Ceiling fans (constant low-frequency hum), auto-rickshaws, horns, and overlapping bazaar chatter cause energy-based/legacy **WebRTC VAD** to false-trigger continuously, locking conversational agents in "listening" state or sending garbage to ASR (`dograh.com` / `picovoice.ai` VAD comparisons).
* **`[INFERENCE]` Required Client Preprocessing Pipeline:**
  1. Request `getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1, sampleRate: { ideal: 16000 } } })`.
  2. Run **on-device noise suppression** (**RNNoise** WASM for low-CPU mobile fan/hum suppression, or **DeepFilterNet** where CPU allows) inside an **`AudioWorkletNode`** before transmission—prevents wasting Sarvam/Groq/Wispr quotas on traffic noise.
  3. Gate chunks with **Silero VAD** (~2 MB ONNX/WASM via `@ricky0123/vad-web`) in 30 ms frames (`speech_prob > 0.5`), plus a **push-to-talk (PTT) fallback button** for extreme ≥80 dB traffic/bazaar environments on Dec 13 live campus demos!

### 4.2 Browser Audio Quirks (`MediaRecorder` vs. `AudioWorklet` vs. WebRTC)
* **`[FACT]` Wispr & Sarvam Format Mismatch with `MediaRecorder`:** Wispr Flow's API (`https://api-docs.wisprflow.ai/quickstart.md`) explicitly warns: *"Flow accepts audio as a base64 string of with 16kHz PCM wav. The MediaRecorder Web API records audio in `.webm` format... Potential gotcha: Web apps by default record `.webm` and not `.wav`."* (Wispr recommends `wavtools` or `AudioWorkletNode` + `OfflineAudioContext` resampling to 16 kHz Int16 PCM).
* **`[FACT]` Chrome Android vs. iOS Safari Traps:**
  * **iOS Safari:** Often ignores `getUserMedia` `sampleRate` constraints (captures at 44.1/48 kHz), suspends `AudioContext` unless `.resume()` is called synchronously inside a user tap/click handler, and exhibits inconsistent `MediaRecorder` MIME/chunk flushing for live streaming.
  * **Android Chrome:** Running `Web Speech API` concurrently with `getUserMedia`/`MediaRecorder` causes **hardware microphone locking**, yielding silent tracks or failed starts.
  * **Production Pattern (`[INFERENCE]`):** Use **`AudioWorkletNode`** (never deprecated `ScriptProcessorNode`) to capture Float32 frames, downsample to **16 kHz mono Int16 PCM** (or Opus over WebRTC `RTCPeerConnection` / DataChannel for ultra-low bandwidth 3G/4G), and avoid `MediaRecorder` completely for real-time streaming.

---

## 5. Actionable Recommendations for Our Hackathon Architecture (`2026-11-25`)

1. **Do NOT gamble Round 2 on unapproved `platform.wisprflow.ai` API keys `[INFERENCE]`:** Unless Wispr distributes hackathon API keys on `25–27 Nov`, build the end-user Indian voice pipeline on **Sarvam `saaras:v4` (`codemix` + `keyterms`) + `bulbul:v4-flash`** (with Deepgram `nova-3` / Groq `whisper-large-v3-turbo` fallback) behind **`AudioWorklet` + Silero VAD + Push-to-Talk**.
2. **Make Wispr Flow genuinely load-bearing (`G2`) via Dual-Mode Design `[INFERENCE]`:**
   * Ship a **first-class Wispr Flow Operator Integration**: downloadable vertical **Dictionary + Snippets JSON** (bulk-importable up to 1,000 entries), **cursor-aware web fields**, **Command Mode** inline actions, and **Wispr Notetaker MCP (`https://api.wisprflow.ai/connect/mcp`)** ingestion for consultation/field transcripts—AND include an optional `WisprFlowAPIAdapter` ready to flip on if hackathon API keys are provided.
3. **Eliminate Demo-Day Failures (`29 Nov` video & `13 Dec` Bengaluru Finale) `[INFERENCE]`:**
   * Pre-fund Sarvam beyond ₹100 before submission; pre-warm/cache TTS phrases; verify **`FLOW4SCALER`** activation early (needs card); include a **Push-to-Talk + Silero VAD toggle** for noisy finale halls; and document the **Android Google Pay/UPI Accessibility workaround** if targeting small-business payments.
