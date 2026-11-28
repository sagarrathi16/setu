"""Verify Wispr 100-Term Dictionary contract & keyless API endpoints end-to-end."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_wispr_dictionary_exact_100_unique_terms(client: TestClient):
    resp = client.get("/api/wispr/dictionary.json")
    assert resp.status_code == 200
    data = resp.json()
    assert data["term_count"] == 100
    terms = data["terms"]
    assert len(terms) == 100
    assert len({t["term"] for t in terms}) == 100
    assert all(len(t["term"]) <= 60 for t in terms)
    assert len(data["command_snippets"]) >= 3
    assert len(data["comparisons"]) >= 3

    csv_resp = client.get("/api/wispr/dictionary.csv")
    assert csv_resp.status_code == 200
    assert csv_resp.headers["content-type"].startswith("text/csv")
    lines = [ln for ln in csv_resp.text.splitlines() if ln.strip()]
    assert len(lines) == 100
    assert lines[0] == "SS 304"
    assert all(len(ln) <= 60 for ln in lines)


def test_keyless_status_and_full_api_flow(client: TestClient):
    st = client.get("/api/status")
    assert st.status_code == 200
    assert client.head("/api/status").status_code == 200
    assert client.head("/").status_code == 200
    sjson = st.json()
    assert sjson["mode"] == "local_deterministic"
    assert sjson["badge_text"] == "Cloud ASR/LLM keys not set — Deterministic Local Engine Active"
    assert sjson["sku_count"] == 160
    assert sjson["freight_hub_count"] == 10

    # Evaluate stale Copper RFQ via API -> hit 409 lock -> bulk update via command -> re-evaluate -> 200 dispatch
    eval_r = client.post(
        "/api/quotes/evaluate",
        json={"raw_text": "XLPE Copper Armoured 4 Core 25 sqmm cable 200m Peenya", "buyer_name": "Metro Build"},
    )
    assert eval_r.status_code == 200
    q1 = eval_r.json()
    assert q1["guard_status"] == "AMBER_LOCKED"

    lock_r = client.post(f"/api/quotes/{q1['quote_id']}/dispatch", json={"override_approved": False})
    assert lock_r.status_code == 409

    # Rate command refresh
    cmd_r = client.post("/api/catalog/rate-command", json={"command_text": "copper cable cost 805 kar do"})
    assert cmd_r.status_code == 200
    assert cmd_r.json()["updated_count"] == 21

    eval_r2 = client.post(
        "/api/quotes/evaluate",
        json={"raw_text": "XLPE Copper Armoured 4 Core 25 sqmm cable 200m Peenya", "buyer_name": "Metro Build"},
    )
    q2 = eval_r2.json()
    assert q2["guard_status"] == "GREEN_READY"

    disp_r = client.post(f"/api/quotes/{q2['quote_id']}/dispatch", json={"override_approved": False})
    assert disp_r.status_code == 200
    assert "COMMERCIAL QUOTATION" in disp_r.json()["whatsapp_text"]
    assert "factory_cost_inr" not in disp_r.json()["whatsapp_text"]

    html_r = client.get(f"/api/quotes/{q2['quote_id']}/export/html")
    assert html_r.status_code == 200
    assert "COMMERCIAL QUOTATION" in html_r.text
    assert "Polycab Halol Plant" not in html_r.text

    csv_r = client.get(f"/api/quotes/{q2['quote_id']}/export/tally_csv")
    assert csv_r.status_code == 200
    assert "QuoteRef,Date,BuyerName" in csv_r.text


def test_asr_transcribe_graceful_keyless_fallback(client: TestClient):
    resp = client.post("/api/asr/transcribe", data={"fixture_id": "rfq_ss304_bhiwandi"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert "800 meter" in data["transcript"]

    live_no_key = client.post(
        "/api/asr/transcribe",
        files={"file": ("mic.wav", b"RIFF0000WAVE", "audio/wav")},
    )
    assert live_no_key.status_code == 200
    lj = live_no_key.json()
    assert lj["error_code"] == "key_not_set"


def test_bundled_wav_fixtures_serve_valid_16khz_pcm(client: TestClient):
    import io
    import wave

    fx_list = client.get("/api/fixtures")
    assert fx_list.status_code == 200
    fixtures = fx_list.json()["fixtures"]
    assert len(fixtures) == 3

    for fx in fixtures:
        r = client.get(f"/api/fixtures/{fx['filename']}")
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("audio/wav")
        with wave.open(io.BytesIO(r.content), "rb") as wf:
            assert wf.getnchannels() == 1
            assert wf.getsampwidth() == 2
            assert wf.getframerate() == 16000
            assert wf.getnframes() > 16000


def test_placeholder_env_keys_do_not_trigger_cloud_mode(client: TestClient, monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "your_sarvam_api_key_here")
    monkeypatch.setenv("DEEPGRAM_API_KEY", "your_deepgram_api_key_here")
    monkeypatch.setenv("GROQ_API_KEY", "your_groq_api_key_here")
    st = client.get("/api/status").json()
    assert st["mode"] == "local_deterministic"
    assert st["providers"]["sarvam"]["configured"] is False
    assert st["badge_text"] == "Cloud ASR/LLM keys not set — Deterministic Local Engine Active"


def test_asr_keyterms_limits_and_hallucination_rescue():
    from backend.asr import (
        SARVAM_B2B_KEYTERMS,
        looks_like_asr_hallucination,
        rescue_asr_transcript,
    )

    assert len(SARVAM_B2B_KEYTERMS) <= 50
    assert all(len(t) <= 64 for t in SARVAM_B2B_KEYTERMS)

    # Detect number-spam gibberish when no industrial anchor exists
    assert looks_like_asr_hallucination("Dhai double six teen chhah chaar teen paanch chhiyasi ek chaalis point paanch.") is True
    assert looks_like_asr_hallucination("SS 304 pipe 3 inch Sch 40 Manesar bhejo") is False

    rescued = rescue_asr_transcript("Triton double s 304 pipe chahi 500 Nhe 100 and 20 meter 25 Square MM Vivandi, 15% discount to do")
    assert "dhai ton" in rescued
    assert "SS 304" in rescued
    assert "chahiye" in rescued
    assert "500 nahi 120 meter" in rescued
    assert "sqmm" in rescued
    assert "Bhiwandi" in rescued
    assert "discount de do" in rescued

    rescued_video = rescue_asr_transcript("SS 304 seamless pipe 1 inch SCH 40 150 litre and 25 pieces 1 inch SS 304 elbow dbhiwandi nahi chakana bhejo")
    assert "150 meter" in rescued_video
    assert "Bhiwandi nahi Chakan" in rescued_video


def test_cloud_asr_chain_auto_rescues_sarvam_hallucination(monkeypatch):
    import asyncio
    from backend import asr

    monkeypatch.setenv("SARVAM_API_KEY", "fake_sarvam")
    monkeypatch.setenv("GROQ_API_KEY", "fake_groq")
    monkeypatch.delenv("DEEPGRAM_API_KEY", raising=False)

    async def fake_sarvam(_client, _key, _bytes, _fn):
        return "Dhai double six teen chhah chaar teen paanch chhiyasi."

    async def fake_groq(_client, _key, _bytes, _fn):
        return "dhai ton SS 304 3 inch Sch 40 pipe Manesar bhejo"

    monkeypatch.setattr(asr, "_call_sarvam_stt", fake_sarvam)
    monkeypatch.setattr(asr, "_call_groq_stt", fake_groq)

    out = asyncio.run(asr.transcribe_audio_bytes(b"RIFF0000WAVE", filename="mic.wav", preferred_provider="auto"))
    assert out["ok"] is True
    assert out["provider_used"] == "groq_whisper_large_v3_turbo"
    assert out["rescued_by_fallback"] is True
    assert "SS 304" in out["transcript"]


def test_asr_upload_size_limit_and_cloud_rate_limit(client: TestClient, monkeypatch):
    from backend import app as app_mod
    from backend import asr

    app_mod._ASR_IP_HITS.clear()
    app_mod._ASR_GLOBAL_HITS.clear()

    oversized = b"0" * (app_mod.MAX_ASR_AUDIO_BYTES + 16)
    big_resp = client.post("/api/asr/transcribe", files={"file": ("huge.wav", oversized, "audio/wav")})
    assert big_resp.status_code == 413

    monkeypatch.setenv("SARVAM_API_KEY", "fake_sarvam")
    monkeypatch.setenv("SETU_ASR_MAX_PER_MIN", "2")

    async def fake_sarvam(_client, _key, _bytes, _fn):
        return "SS 304 pipe 2 inch Sch 40 100 meter Bhiwandi"

    monkeypatch.setattr(asr, "_call_sarvam_stt", fake_sarvam)

    r1 = client.post(
        "/api/asr/transcribe",
        headers={"X-Forwarded-For": "203.0.113.9"},
        files={"file": ("mic.wav", b"RIFF0000WAVE", "audio/wav")},
    )
    r2 = client.post(
        "/api/asr/transcribe",
        headers={"X-Forwarded-For": "203.0.113.9"},
        files={"file": ("mic.wav", b"RIFF0000WAVE", "audio/wav")},
    )
    r3 = client.post(
        "/api/asr/transcribe",
        headers={"X-Forwarded-For": "203.0.113.9"},
        files={"file": ("mic.wav", b"RIFF0000WAVE", "audio/wav")},
    )
    assert r1.status_code == 200 and r1.json()["ok"] is True
    assert r2.status_code == 200 and r2.json()["ok"] is True
    assert r3.status_code == 200 and r3.json()["error_code"] == "rate_limited"

    # Bundled sample clips never consume cloud rate limits
    fx = client.post(
        "/api/asr/transcribe",
        headers={"X-Forwarded-For": "203.0.113.9"},
        data={"fixture_id": "rfq_ss304_bhiwandi"},
    )
    assert fx.status_code == 200 and fx.json()["ok"] is True



