"""Gabarits, rendu Markdown sûr, utilitaires communs."""
import html
import re
from pathlib import Path

import markdown as md
from fastapi import Request
from fastapi.templating import Jinja2Templates
from markupsafe import Markup

from . import config, i18n
from .security import can, csrf_token, ROLES

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


def render_md(text: str, lang: str = "fr") -> Markup:
    """Markdown → HTML. Le HTML brut est neutralisé (anti-XSS) avant conversion."""
    text = (text or "").replace("{lang}", lang)
    safe = html.escape(text, quote=False).replace("&gt; ", "> ").replace("\n&gt;", "\n>")
    if safe.startswith("&gt;"):
        safe = ">" + safe[4:]
    out = md.markdown(safe, extensions=["tables", "fenced_code", "sane_lists"])
    out = re.sub(r'href="(?!https?://|/|#|mailto:)[^"]*"', 'href="#"', out)  # pas de javascript:
    return Markup(out)


def lang_of(request: Request) -> str:
    lang = request.path_params.get("lang") or request.session.get("lang") or config.DEFAULT_LANG
    return lang if lang in config.LANGS else config.DEFAULT_LANG


def render(request: Request, name: str, ctx: dict | None = None, status: int = 200, lang: str | None = None):
    lang = lang or lang_of(request)
    c = {
        "request": request, "lang": lang, "dir": "rtl" if lang in config.RTL_LANGS else "ltr",
        "t": lambda s: i18n.t(s, lang), "csrf": csrf_token(request), "config": config, "md": lambda s: render_md(s, lang),
        "LANGS": config.LANGS, "LANG_NAMES": {"fr": "Français", "en": "English", "so": "Soomaali", "ar": "العربية"},
        "can": can, "ROLES": ROLES, "path_no_lang": re.sub(r"^/(fr|en|so|ar)", "", request.url.path) or "/",
    }
    c.update(ctx or {})
    return TEMPLATES.TemplateResponse(request, name, c, status_code=status)


TEMPLATES.env.filters["md"] = render_md
