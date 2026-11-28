# Go-To-Market, Demo Script & Text-First PDF Pitch Deck: `Setu`

**Event:** India Runs on Voice | A Scaler × Wispr Flow Hackathon (`https://hackos.scaler.com/wispr/`)  
**Product:** **`Setu`** *(Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk)*  
**HackOS Submission Selections:** Basis: **`A new idea`** · Theme: **`Livelihoods and small business`** · Deck PDF: [`setu-pitch-deck.pdf`](./setu-pitch-deck.pdf)

---

## 1. Exact `2:40` (`160s`) YouTube Demo Script (Strictly `<= 3:00` Unlisted/Public)

### `0:00 – 0:25` (`25s`) | Hook: IndiaMART 1–5 Min Speed-to-Quote Pain
* **On-Screen Action:** Open `http://localhost:3000/` cleanly on **`Quotes`**.
* **Spoken Narration:**
  > *"Across India, over 200,000 SME steel, cable, and packaging suppliers spend lakhs every year buying leads on IndiaMART and WhatsApp. When an inquiry drops, the first two vendors to quote accurately win the deal. Yet reps burn 20 minutes per quote — translating Hinglish voice notes, calculating pipe weights in Excel, checking volatile copper prices, and hiding their factory costs. If they rush on a stale metal rate, they lose money."*

### `0:25 – 0:45` (`20s`) | Solution Overview (`Setu`)
* **On-Screen Action:** Sweep cursor across **`New Quote`** box -> **`Your Profit`** bar -> Customer Quote card (**`Send on WhatsApp`**, **`Print Quote`**, **`Tally CSV`**).
* **Spoken Narration:**
  > *"That's why we built **Setu** — a voice-first RFQ-to-quote desk built for Indian inside-sales teams. Speak once in messy Hinglish, and Setu parses multi-item specs, calculates exact ASTM pipe weights, freight, and HSN GST slabs, protects your factory cost in a private SQLite vault, and creates a clean WhatsApp quote in seconds."*

### `0:45 – 1:15` (`30s`) | Live Trial #1: Wispr Flow Desktop + 100-Word CSV Dictionary
* **On-Screen Action:** Click **`New Quote`** box, hold **Wispr Flow** hotkey, say `"dhai ton SS 304 3 inch Sch 40 pipe Manesar bhejo"`, click **`Get Quote`** (`2,500.0 kg · ~243.9 m · 41 × 6m pipes`, `Manesar ₹10,750`, `Total ₹8,82,935`, `Your Profit: ₹1,17,500 (15.9%)`).
* **Spoken Narration:**
  > *"Trial one: desktop dictation with Wispr Flow, powered by our 100-term industrial dictionary. Watch: [HOLD WISPR HOTKEY & SPEAK RFQ]. Zero typos on SS 304, Sch 40, or Manesar. I hit Get Quote — Setu converts 2.5 tons into 41 six-meter pipes, adds Manesar freight and 18% GST, and shows ₹1,17,500 profit privately while keeping total accuracy for the buyer."*

### `1:15 – 1:55` (`40s`) | Live Trial #2: In-App `Speak` Mic (`Sarvam saaras:v4`) + Cost Privacy
* **On-Screen Action:** Click **`Speak`** -> watch green **`Listening`** meter -> say `"SS 304 seamless pipe 1 inch Sch 80 150 meter and 25 piece 1 inch SS 304 elbow Peenya nahi Chakan bhejo GST inclusive"` -> click **`Stop`** (`2` items parsed, `Chakan`, `Total ₹2,12,524`, `Profit ₹27,999`) -> toggle **`My Cost`** -> click **`Send on WhatsApp`** -> show **`Open WhatsApp`**.
* **Spoken Narration:**
  > *"Trial two: no Wispr installed? Any rep on Chrome can tap Speak right inside Setu, powered by Sarvam saaras:v4 in code-mix mode with domain keyterms and Whisper/Deepgram fallback. Notice how Setu caught 'Peenya nahi Chakan' mid-sentence, split both seamless pipe and elbows across HSN 7304 and 7307, and computed inclusive GST. My supplier rates stay inside 'My Cost', completely stripped when I hit Send on WhatsApp."*

### `1:55 – 2:15` (`20s`) | Stale Alloy Protection (`Rate Check Needed Before Sending`)
* **On-Screen Action:** Click **`Copper Cable`** sample -> highlight yellow **`Rate Check Needed Before Sending`** + locked **`Unlock Rate to Send`** -> click **`Update & Unlock`** -> flips green immediately.
* **Spoken Narration:**
  > *"Setu also protects SMEs from quoting old metal prices. On copper cable, the sheet is 12 days old — so dispatch locks automatically until the rep checks and refreshes the factory cost in one click."*

### `2:15 – 2:40` (`25s`) | Wispr `Voice Pack` CSV Export, Keyless Docker & Close
* **On-Screen Action:** Switch to **`Voice Pack`** tab (`Normal Voice Typing vs. Wispr Dictionary`, `Boxes | List`, **`Download CSV for Wispr (100 words)`** -> `wispr-setu-100.csv`), brief glance at **`Rate List`**.
* **Spoken Narration:**
  > *"Inside Voice Pack, any supplier can download our headerless 100-term CSV directly for Wispr Flow Desktop — cutting industrial misrecognitions that generic voice typing drops. And for reliability, the whole stack runs inside one `docker compose up` container with automatic fallback from Sarvam to Groq Whisper, Deepgram, and a 100% offline deterministic engine — profitable at ₹2,500 to ₹5,000 per sales desk per month. This is Setu."*

---

## 2. Selectable Text Pitch Deck PDF
Generated cleanly by `python scripts/build_pitch_deck.py` into [`docs/go-to-market/setu-pitch-deck.pdf`](./setu-pitch-deck.pdf) (10 landscape slides, 100% selectable text covering Problem, Solution, Market, Architecture/Fallbacks, Unit Economics `~65–75%` margin, and Cluster GTM).
