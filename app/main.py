"""Point d'entrée : uvicorn app.main:app"""
import base64
import hmac
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from . import config, i18n
from .admin import Redirect, purge_expired
from .admin import router as admin_router
from .portal import router as portal_router
from .api import router as api_router
from .db import SessionLocal
from .public import router as public_router
from .seed import init_db
from .web import render


@asynccontextmanager
async def lifespan(app):
    init_db()
    i18n.load()
    with SessionLocal() as db:
        purge_expired(db)  # durées de conservation appliquées à chaque démarrage
    yield


app = FastAPI(title="ADESEP INTERNATIONAL — API", version="1.0", lifespan=lifespan,
              docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")

CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
       "connect-src 'self' https://www.ebi.ac.uk; frame-src https://www.openstreetmap.org; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    # Public presentation pages are open; keep preview protection on all other routes.
    path = request.url.path
    parts = path.strip("/").split("/")
    public_page = request.method in ("GET", "HEAD") and (
        path in ("/", "/health", "/robots.txt", "/sitemap.xml", "/sw.js", "/manifest.webmanifest")
        or path.startswith("/static/")
        or (parts[0] in ("fr", "en", "so", "ar") and (
            len(parts) == 1 or (len(parts) == 2 and parts[1] != "espace")
            or (len(parts) == 3 and parts[1] in ("programme", "activite"))
        ))
    )
    if config.PREVIEW_PASSWORD and not public_page:
        auth = request.headers.get("authorization", "")
        ok = False
        if auth.startswith("Basic "):
            try:
                _, _, pw = base64.b64decode(auth[6:]).decode().partition(":")
                ok = hmac.compare_digest(pw, config.PREVIEW_PASSWORD)
            except Exception:  # noqa: BLE001
                ok = False
        if not ok and not request.url.path.startswith("/api/v1"):
            return Response("Version de test privée", status_code=401, headers={"WWW-Authenticate": 'Basic realm="ADESEP test"'})
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if not request.url.path.startswith("/api/docs"):
        resp.headers["Content-Security-Policy"] = CSP
    if config.COOKIE_SECURE:
        resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if request.url.path.startswith("/admin"):
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Robots-Tag"] = "noindex"
    return resp


app.add_middleware(SessionMiddleware, secret_key=config.SECRET_KEY, session_cookie="adesep_session",
                   max_age=8 * 3600, same_site="lax", https_only=config.COOKIE_SECURE)
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")


@app.exception_handler(Redirect)
async def _redirect(request: Request, exc: Redirect):
    return RedirectResponse(exc.url, status_code=303)


@app.exception_handler(HTTPException)
async def _http(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return Response(f'{{"detail": "{exc.detail}"}}', status_code=exc.status_code, media_type="application/json")
    lang = "fr" if request.url.path.startswith("/admin") else None
    return render(request, "error.html", {"code": exc.status_code, "detail": exc.detail, "nav": [], "footer": []}, status=exc.status_code, lang=lang)


app.include_router(api_router)
app.include_router(admin_router)
app.include_router(portal_router)
app.include_router(public_router)
