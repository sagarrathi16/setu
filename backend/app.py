"""FastAPI server serving Setu Quote Engine API & Self-Hosted React SPA on :3000."""

from __future__ import annotations

import os
import time
from collections import OrderedDict, deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

try:
    from dotenv import load_dotenv

    if os.getenv("SETU_IGNORE_DOTENV", os.getenv("BHAAVBOL_IGNORE_DOTENV")) != "1":
        load_dotenv(override=False)
except ImportError:
    pass

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from backend.asr import (
    BUNDLED_WAV_FIXTURES,
    FIXTURES_DIR,
    get_runtime_asr_status,
    transcribe_audio_bytes,
)
from backend.db import (
    bulk_update_rate_by_filter,
    get_all_hubs,
    get_quote,
    init_db,
    list_skus,
    update_sku_rate,
)
from backend.parser import parse_rate_update_command
from backend.quote_engine import (
    dispatch_quote,
    evaluate_rfq,
    render_formal_quotation_html,
    render_tally_csv,
)
from backend.schemas import (
    BuyerQuotePublic,
    DispatchQuoteRequest,
    EvaluateQuoteRequest,
    RateCommandRequest,
    RateUpdateRequest,
)
from backend.wispr import get_wispr_dictionary_csv, get_wispr_pack_payload


STATIC_DIST_DIR = Path(
    os.getenv("SETU_STATIC_DIR")
    or os.getenv("BHAAVBOL_STATIC_DIR")
    or (Path(__file__).resolve().parent.parent / "frontend" / "dist")
)

MAX_ASR_AUDIO_BYTES = 2 * 1024 * 1024  # 2 MB (~64s 16 kHz mono WAV)
_ASR_IP_HITS: OrderedDict[str, deque[float]] = OrderedDict()
_ASR_GLOBAL_HITS: deque[float] = deque()


def _client_ip(request: Request) -> str:
    forwarded = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip()
    if forwarded:
        return forwarded
    return request.client.host if request.client else "unknown"


def _allow_live_cloud_asr(ip: str) -> bool:
    """Protect free ASR credits on public hosted instances with bounded per-IP and global windows."""
    max_per_min = int(os.getenv("SETU_ASR_MAX_PER_MIN", "15"))
    max_per_hour = int(os.getenv("SETU_ASR_MAX_PER_HOUR", "120"))
    now = time.monotonic()

    while _ASR_GLOBAL_HITS and now - _ASR_GLOBAL_HITS[0] > 3600.0:
        _ASR_GLOBAL_HITS.popleft()
    if len(_ASR_GLOBAL_HITS) >= max_per_hour:
        return False

    ip_q = _ASR_IP_HITS.get(ip)
    if ip_q is None:
        if len(_ASR_IP_HITS) >= 1000:
            _ASR_IP_HITS.popitem(last=False)
        ip_q = deque()
        _ASR_IP_HITS[ip] = ip_q
    else:
        _ASR_IP_HITS.move_to_end(ip)

    while ip_q and now - ip_q[0] > 60.0:
        ip_q.popleft()
    if len(ip_q) >= max_per_min:
        return False

    ip_q.append(now)
    _ASR_GLOBAL_HITS.append(now)
    return True


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Setu API",
        version="1.0.0",
        description="Voice-First B2B Manufacturing & Wholesale RFQ-to-Quote Desk",
        lifespan=lifespan,
    )

    @app.api_route("/api/status", methods=["GET", "HEAD"])
    def api_status() -> dict[str, Any]:
        skus = list_skus(limit=500)
        stale_count = sum(1 for s in skus if s["stale_flag"])
        hubs = get_all_hubs()
        status = get_runtime_asr_status()
        return {
            "service": "setu",
            "status": "ok",
            "sku_count": len(skus),
            "stale_sku_count": stale_count,
            "freight_hub_count": len(hubs),
            **status,
        }

    @app.get("/api/hubs")
    def api_hubs() -> list[dict[str, Any]]:
        return get_all_hubs()

    @app.get("/api/catalog")
    def api_catalog(
        q: str = Query(default=""),
        category: str = Query(default=""),
        stale_only: bool = Query(default=False),
    ) -> dict[str, Any]:
        items = list_skus(query=q, category=category, stale_only=stale_only, limit=300)
        return {"count": len(items), "items": items}

    @app.post("/api/catalog/{sku_id}/rate")
    def api_update_sku_rate(sku_id: int, body: RateUpdateRequest) -> dict[str, Any]:
        updated = update_sku_rate(sku_id, body.factory_cost_inr, body.list_price_inr)
        if not updated:
            raise HTTPException(status_code=404, detail=f"SKU {sku_id} not found")
        return {"updated": updated}

    @app.post("/api/catalog/rate-command")
    def api_rate_command(body: RateCommandRequest) -> dict[str, Any]:
        parsed = parse_rate_update_command(body.command_text)
        if not parsed:
            raise HTTPException(
                status_code=422,
                detail="Could not understand rate command. Example: 'SS 304 rate update 255' or 'copper cable cost 890 kar do'.",
            )
        updated_rows = bulk_update_rate_by_filter(
            grade_match=parsed["grade_match"],
            category_match=parsed["category_match"],
            new_cost_inr=parsed["new_cost_inr"],
        )
        return {
            "parsed_command": parsed,
            "updated_count": len(updated_rows),
            "updated_items": updated_rows[:10],
        }

    @app.post("/api/quotes/evaluate")
    def api_evaluate_quote(body: EvaluateQuoteRequest):
        return evaluate_rfq(raw_text=body.raw_text, buyer_name=body.buyer_name)

    @app.post("/api/quotes/{quote_id}/dispatch")
    def api_dispatch_quote(quote_id: str, body: DispatchQuoteRequest):
        code, payload = dispatch_quote(
            quote_id=quote_id,
            override_approved=body.override_approved,
            override_note=body.override_note,
        )
        if code != 200:
            return JSONResponse(status_code=code, content=payload)
        return payload

    @app.get("/api/quotes/{quote_id}/export/{fmt}")
    def api_export_quote(quote_id: str, fmt: str):
        rec = get_quote(quote_id)
        if not rec:
            raise HTTPException(status_code=404, detail=f"Quote {quote_id} not found")
        if rec["guard_status"] == "AMBER_LOCKED" and not rec["override_approved"]:
            raise HTTPException(
                status_code=409,
                detail="Quote is locked by AMBER_MARGIN_GUARD. Refresh stale rates or confirm override before exporting.",
            )
        buyer_quote = BuyerQuotePublic.model_validate_json(rec["buyer_payload_json"])
        if fmt == "html":
            return HTMLResponse(content=render_formal_quotation_html(buyer_quote))
        elif fmt == "tally_csv":
            csv_txt = render_tally_csv(buyer_quote)
            return PlainTextResponse(
                content=csv_txt,
                media_type="text/csv",
                headers={"Content-Disposition": f'attachment; filename="{quote_id}-tally.csv"'},
            )
        raise HTTPException(status_code=400, detail="Format must be 'html' or 'tally_csv'")

    @app.get("/api/wispr/dictionary.json")
    def api_wispr_dictionary(download: bool = Query(default=False)):
        payload = get_wispr_pack_payload()
        headers = {"Content-Disposition": 'attachment; filename="wispr-setu-100.json"'} if download else {}
        return JSONResponse(content=payload, headers=headers)

    @app.get("/api/wispr/dictionary.csv")
    def api_wispr_dictionary_csv():
        csv_txt = get_wispr_dictionary_csv()
        return PlainTextResponse(
            content=csv_txt,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="wispr-setu-100.csv"'},
        )

    @app.get("/api/fixtures")
    def api_fixtures() -> dict[str, Any]:
        return {"fixtures": BUNDLED_WAV_FIXTURES}

    @app.get("/api/fixtures/{filename}")
    def api_fixture_wav(filename: str):
        allowed = {f["filename"] for f in BUNDLED_WAV_FIXTURES}
        if filename not in allowed:
            raise HTTPException(status_code=404, detail="Unknown WAV fixture")
        path = FIXTURES_DIR / filename
        if not path.is_file():
            raise HTTPException(status_code=404, detail="Fixture audio file missing")
        return FileResponse(path=str(path), media_type="audio/wav", filename=filename)

    @app.post("/api/asr/transcribe")
    async def api_asr_transcribe(
        request: Request,
        file: UploadFile | None = File(default=None),
        fixture_id: str | None = Form(default=None),
        provider: str = Form(default="auto"),
    ) -> dict[str, Any]:
        audio_bytes = b""
        fname = "mic.wav"
        if file is not None:
            audio_bytes = await file.read(MAX_ASR_AUDIO_BYTES + 1)
            if len(audio_bytes) > MAX_ASR_AUDIO_BYTES:
                raise HTTPException(
                    status_code=413,
                    detail="Audio clip exceeds 2 MB limit (max ~60s speech).",
                )
            fname = file.filename or "mic.wav"
        elif fixture_id:
            for fix in BUNDLED_WAV_FIXTURES:
                if fix["id"] == fixture_id or fix["filename"] == fixture_id:
                    fpath = FIXTURES_DIR / fix["filename"]
                    if fpath.is_file():
                        audio_bytes = fpath.read_bytes()
                        fname = fix["filename"]
                    break
        if file is not None and not fixture_id and get_runtime_asr_status()["mode"] == "cloud_assisted":
            if not _allow_live_cloud_asr(_client_ip(request)):
                return {
                    "ok": False,
                    "provider_used": "local_deterministic",
                    "keyless_fallback": True,
                    "error_code": "rate_limited",
                    "notice": (
                        "Live voice rate limit reached — pause a moment, dictate via Wispr Flow, "
                        "paste text, or play Samples."
                    ),
                    "bytes_received": len(audio_bytes),
                }
        return await transcribe_audio_bytes(
            audio_bytes=audio_bytes,
            filename=fname,
            fixture_id=fixture_id,
            preferred_provider=provider,
        )

    # Self-hosted React SPA mount (active when built frontend/dist exists)
    assets_dir = STATIC_DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.api_route("/{full_path:path}", methods=["GET", "HEAD"], include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API route not found")
        index_file = STATIC_DIST_DIR / "index.html"
        if index_file.is_file():
            return FileResponse(str(index_file), media_type="text/html")
        return HTMLResponse(
            "<html><head><title>Setu</title></head><body><h1>Setu Backend Running</h1>"
            "<p>Frontend bundle not built yet. Run <code>npm run build</code> inside <code>frontend/</code>.</p></body></html>"
        )

    return app


app = create_app()
