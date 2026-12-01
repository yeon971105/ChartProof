"""Public sample-only entry point for the genuine ChartProof workspace."""
import asyncio
import base64
import hashlib
import json
import os
from pathlib import Path

from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

# No hosted demo path may use private credentials or perform a paid model call.
for name in ("HACKATHON_LIVE_APPROVED", "CHARTPROOF_PUBLIC_PAIR_LIVE",
             "CHARTPROOF_PERSONAL_CREDITS_VERIFIED"):
    os.environ[name] = "false"
os.environ.pop("MODEL_API_KEY", None)

from app.main import app as private_app

samples = Path(__file__).resolve().parent / "app/static/demo-mismatch"
allowed_hashes = frozenset(hashlib.sha256((samples / filename).read_bytes()).digest()
                           for filename in ("before.pdf", "after.pdf"))
gate = asyncio.Semaphore(1)
read_paths = {"/api/health"}
page = samples.parent / "sessions.html"
banner = '''<aside aria-label="Public sample demo" style="position:fixed;inset:auto 1rem 1rem auto;z-index:50;max-width:min(24rem,calc(100vw - 2rem));background:#fff;color:#1f2937;border:1px solid #d5deeb;border-radius:12px;padding:.65rem .85rem;box-shadow:0 4px 16px #11182725;font:14px/1.5 system-ui">
<strong>Try ChartProof with sample files</strong><br>
<a href="/static/demo-mismatch/before.pdf" download="Original.pdf">Download original</a> · <a href="/static/demo-mismatch/after.pdf" download="Revision.pdf">Download revision</a><br>
Upload both in order. This public demo processes only these samples and does not call Muse Ember live.
</aside>'''

pdf_paths = {"/api/document/pdf", "/api/document/discover", "/api/document/review"}
max_body = 2 * max((samples / name).stat().st_size for name in ("before.pdf", "after.pdf")) + 8192

async def app(scope, receive, send):
    if scope["type"] == "lifespan":
        return await private_app(scope, receive, send)
    if scope["type"] != "http":
        return
    path, method = scope["path"], scope["method"]

    async def reply(message, status):
        return await JSONResponse({"detail": message}, status)(scope, receive, send)

    if method in {"GET", "HEAD"} and path == "/":
        return await RedirectResponse("/sessions", status_code=307)(scope, receive, send)
    if method in {"GET", "HEAD"} and path == "/sessions":
        html = page.read_text(encoding="utf-8").replace("</body>", banner + "</body>", 1)
        return await HTMLResponse(html)(scope, receive, send)
    if method in {"GET", "HEAD"} and (path in read_paths or path.startswith("/static/")):
        return await private_app(scope, receive, send)
    if method != "POST" or path not in pdf_paths:
        return await reply("This action is not available in the public sample demo.", 404)

    body = bytearray()
    while True:
        message = await receive()
        if message["type"] != "http.request":
            return
        body.extend(message.get("body", b""))
        if len(body) > max_body:
            return await reply("Use the bundled sample PDFs in the public demo.", 413)
        if not message.get("more_body", False):
            break

    try:
        if path.endswith("/review"):
            data = json.loads(body)
            if not isinstance(data, dict) or data.get("extractor", "rules") != "rules":
                return await reply("Live model calls are disabled in the public demo.", 403)
            pdf = base64.b64decode(data["pdf"], validate=True)
        else:
            pdf = body
        if hashlib.sha256(pdf).digest() not in allowed_hashes:
            return await reply("Use the bundled sample PDFs in the public demo.", 422)
    except (KeyError, TypeError, ValueError):
        return await reply("Use the bundled sample PDFs in the public demo.", 422)

    if gate.locked():
        return await reply("The demo is busy; please try again in a moment.", 429)
    async def replay():
        nonlocal body
        if body is not None:
            content, body = bytes(body), None
            return {"type": "http.request", "body": content, "more_body": False}
        return await receive()
    async with gate:
        return await private_app(scope, replay, send)
