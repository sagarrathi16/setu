"""Headless Playwright browser QA against live keyless container on :3000."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from playwright.sync_api import sync_playwright


def run_qa(base_url: str, screenshots_dir: Path) -> None:
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = None
        for kwargs in ({}, {"channel": "msedge"}, {"channel": "chrome"}):
            try:
                browser = p.chromium.launch(headless=True, **kwargs)
                break
            except Exception:
                continue
        if browser is None:
            raise RuntimeError("No Chromium/Edge/Chrome browser binary available for Playwright")

        # ------------------------------------------------------------------
        # 1. Desktop 1440x900 Light + Dark + All Consumer Flows + Zero CDN check
        # ------------------------------------------------------------------
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        console_errors: list[str] = []
        page_errors: list[str] = []
        external_urls: list[str] = []
        failed_requests: list[str] = []

        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: page_errors.append(str(exc)))
        page.on(
            "request",
            lambda req: external_urls.append(req.url)
            if not req.url.startswith(base_url) and not req.url.startswith("data:") and not req.url.startswith("blob:")
            else None,
        )
        page.on(
            "response",
            lambda res: failed_requests.append(f"{res.status} {res.url}")
            if res.status >= 400 and "/dispatch" not in res.url
            else None,
        )

        page.goto(base_url, wait_until="networkidle")
        page.get_by_text("QUO-2026-").first.wait_for(timeout=10000)

        # Verify keyless status badge visible & Speak is directly disabled with red API-key-not-set notice
        badge = page.get_by_text("Cloud ASR/LLM keys not set — Deterministic Local Engine Active")
        assert badge.is_visible(), "Keyless engine status badge missing!"
        speak_btn = page.get_by_role("button", name="Speak")
        assert speak_btn.is_disabled(), "Speak button should be disabled when keyless!"
        err_note = page.get_by_text("Live mic denied — API key not set").first
        err_note.wait_for(timeout=5000)
        note_text = err_note.inner_text()
        for hidden_env in ("SARVAM_API_KEY", "DEEPGRAM_API_KEY", "GROQ_API_KEY"):
            assert hidden_env not in note_text, f"Exposed env var name {hidden_env}!"

        # Screenshot 1: Clean Consumer Light Desktop
        page.screenshot(path=str(screenshots_dir / "bhaavbol-desktop-light.png"), full_page=True)

        # Test manual Get Quote button with carton inquiry
        box = page.get_by_role("textbox", name="Speak or paste WhatsApp RFQ message")
        box.fill("5-Ply corrugated carton box 18x12x12, 500 pcs Chakan HSN 4819 GST extra")
        page.get_by_role("button", name="Get Quote").click()
        page.get_by_text("5-Ply Corrugated Carton Box 18x12x12").first.wait_for(timeout=10000)

        # Click all 3 voice samples & verify audio & parser update cleanly
        page.get_by_role("button", name="SS 304 · 800m").click()
        page.get_by_text("SS 304 ERW Pipe 2 inch Sch 40").first.wait_for(timeout=10000)
        page.get_by_role("button", name="Pipe + Flange").click()
        page.get_by_text("Rate Check Needed Before Sending").wait_for(timeout=10000)

        # Click WAV Clip 2 (Copper Cable >7d Stale -> friendly Rate Check Lock)
        page.get_by_role("button", name="Copper Cable").click()
        page.get_by_text("factory cost rate is older than 7 days").wait_for(timeout=10000)
        assert page.get_by_role("button", name="Unlock Rate to Send").is_disabled()
        page.screenshot(path=str(screenshots_dir / "bhaavbol-amber-lock.png"), full_page=True)

        # Inline Update & Unlock -> Send on WhatsApp -> verify Open WhatsApp href
        page.get_by_role("button", name="Update & Unlock").click()
        page.get_by_text("Your Profit:").first.wait_for(timeout=10000)
        dispatch_btn = page.get_by_role("button", name="Send on WhatsApp")
        assert dispatch_btn.is_enabled()
        dispatch_btn.click()
        page.get_by_role("button", name="Copy Text").wait_for(timeout=10000)
        wa_link = page.get_by_role("link", name="Open WhatsApp")
        assert wa_link.get_attribute("href", timeout=5000).startswith("https://wa.me/?text=")

        # Toggle Dark Mode and capture Voice Pack tab (Box + List layouts)
        page.get_by_role("button", name="Switch to Dark theme").click()
        page.get_by_role("button", name="Voice Pack").click()
        page.get_by_text("Normal Voice Typing vs. Wispr Dictionary").wait_for(timeout=10000)
        page.screenshot(path=str(screenshots_dir / "bhaavbol-dark-wispr.png"), full_page=True)
        page.get_by_role("button", name="List", exact=True).click()
        page.get_by_text(re.compile(r"Say:.*stainless steel three zero four")).wait_for(timeout=5000)
        page.screenshot(path=str(screenshots_dir / "bhaavbol-dark-wispr-list.png"), full_page=True)

        # Verify 0 private vault strings inside Customer Quote sheet
        page.get_by_role("button", name="Quotes").click()
        buyer_sheet = page.get_by_label("Buyer Public Quotation Sheet").inner_text()
        for leak_term in ("factory_cost", "Polycab Halol Plant", "Floor Margin", "Rate Age"):
            assert leak_term not in buyer_sheet, f"Leaked '{leak_term}' inside Customer Quote!"

        # ------------------------------------------------------------------
        # 2. Check Laptop 1200x800 (Zero horizontal clipping!)
        # ------------------------------------------------------------------
        laptop_ctx = browser.new_context(viewport={"width": 1200, "height": 800})
        laptop_page = laptop_ctx.new_page()
        laptop_page.goto(base_url, wait_until="networkidle")
        laptop_page.get_by_text("QUO-2026-").first.wait_for(timeout=10000)
        assert not laptop_page.evaluate("document.documentElement.scrollWidth > window.innerWidth"), "1200px overflow!"

        # ------------------------------------------------------------------
        # 3. Remote Insecure HTTP Origin Simulation (isSecureContext = false)
        # ------------------------------------------------------------------
        insecure_ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        insecure_page = insecure_ctx.new_page()
        insecure_errors: list[str] = []
        insecure_page.on("pageerror", lambda exc: insecure_errors.append(str(exc)))
        insecure_page.on("console", lambda msg: insecure_errors.append(msg.text) if msg.type == "error" else None)
        insecure_page.add_init_script(
            """
            Object.defineProperty(window, 'isSecureContext', { get: () => false });
            Object.defineProperty(navigator, 'mediaDevices', { get: () => undefined });
            """
        )
        insecure_page.goto(base_url, wait_until="networkidle")
        insecure_page.get_by_text("Mic Off (HTTP)").wait_for(timeout=10000)
        insecure_page.get_by_text("non-HTTPS remote IP").wait_for(timeout=10000)
        assert not insecure_errors, f"Insecure HTTP origin had errors: {insecure_errors}"

        # ------------------------------------------------------------------
        # 4. Mobile 390x844 Clean Responsive Layout
        # ------------------------------------------------------------------
        mobile_ctx = browser.new_context(viewport={"width": 390, "height": 844})
        mobile_page = mobile_ctx.new_page()
        mobile_page.goto(base_url, wait_until="networkidle")
        mobile_page.get_by_text("QUO-2026-").first.wait_for(timeout=10000)
        overflow = mobile_page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        assert not overflow, "Mobile 390px horizontal overflow detected!"
        mobile_page.screenshot(path=str(screenshots_dir / "bhaavbol-mobile-light.png"), full_page=True)

        assert not console_errors, f"Console errors: {console_errors}"
        assert not page_errors, f"Uncaught page errors: {page_errors}"
        assert not external_urls, f"External CDN URLs requested: {external_urls}"
        assert not failed_requests, f"Failed requests: {failed_requests}"

        browser.close()
        print("PASS: All Playwright desktop/laptop/dark/mobile/insecure-HTTP & zero-CDN QA checks green!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:3000")
    parser.add_argument("--out", default="tmp-qa")
    args = parser.parse_args()
    run_qa(args.url, Path(args.out))
