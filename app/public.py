"""Site public : pages, programmes, listes, formulaires, recherche, SEO."""
import secrets
import time
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse, Response
from itsdangerous import BadSignature, URLSafeSerializer
from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from . import config, content, mailer
from .db import get_db
from .entities import MODELS
from .forms_def import FORM_BY_KEY, FORMS, validate
from .models import Page, Sequence, Submission, now
from .security import check_csrf, client_key, rate_limited
from .web import render

router = APIRouter()
_signer = URLSafeSerializer(config.SECRET_KEY, salt="form-ts")
LANG_RE = "{lang}"


def ok_lang(lang: str):
    if lang not in config.LANGS:
        raise HTTPException(status_code=404)


def get_page(db: Session, slug: str, lang: str) -> tuple[Page | None, bool]:
    """Retourne (page, traduite ?). Repli sur le français."""
    p = db.scalar(select(Page).where(Page.slug == slug, Page.lang == lang, Page.status != "brouillon"))
    if p:
        return p, True
    p = db.scalar(select(Page).where(Page.slug == slug, Page.lang == "fr", Page.status != "brouillon"))
    return p, lang == "fr"


def nav(db: Session, lang: str):
    titles = {p.slug: p.title for p in db.scalars(select(Page).where(Page.lang == "fr"))}
    return [(group, [(s, titles.get(s, s)) for s in slugs]) for group, slugs in content.NAV], \
           [(s, titles.get(s, s)) for s in content.FOOTER_LEGAL]


def page_ctx(db, lang, **kw):
    n, f = nav(db, lang)
    return {"nav": n, "footer": f, **kw}


@router.get("/")
def root(request: Request):
    pref = request.headers.get("accept-language", "")[:2]
    return RedirectResponse(f"/{pref if pref in config.LANGS else 'fr'}/", status_code=302)


@router.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok"}


@router.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    if config.PREVIEW_PASSWORD:
        return "User-agent: *\nDisallow: /\n"
    return f"User-agent: *\nDisallow: /admin\nDisallow: /api\nSitemap: {config.SITE_URL}/sitemap.xml\n"


@router.get("/sitemap.xml")
def sitemap(db: Session = Depends(get_db)):
    urls = []
    slugs = [p.slug for p in db.scalars(select(Page).where(Page.lang == "fr", Page.status != "brouillon"))]
    for lang in config.LANGS:
        urls.append(f"{config.SITE_URL}/{lang}/")
        urls += [f"{config.SITE_URL}/{lang}/{s}" for s in slugs if s != "accueil" and not s.startswith("prog-")]
        urls += [f"{config.SITE_URL}/{lang}/programme/{k}" for k in content.PROGRAM_SLUGS]
        urls += [f"{config.SITE_URL}/{lang}/formulaire/{f.key}" for f in FORMS]
    body = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>',
                    media_type="application/xml")


@router.get(f"/{LANG_RE}/")
def home(request: Request, lang: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    request.session["lang"] = lang
    page, _ = get_page(db, "accueil", lang)
    progs = [(k, get_page(db, slug, lang)[0]) for k, slug in content.PROGRAM_SLUGS.items()]
    return render(request, "home.html", page_ctx(db, lang, page=page, progs=progs, poles=content.POLES))


@router.get(f"/{LANG_RE}/recherche")
def search(request: Request, lang: str, q: str = "", db: Session = Depends(get_db)):
    ok_lang(lang)
    q = q.strip()[:100]
    results = []
    if len(q) >= 2:
        like = f"%{q}%"
        results = db.scalars(select(Page).where(Page.lang == "fr", Page.status != "brouillon",
                                                or_(Page.title.ilike(like), Page.summary.ilike(like), Page.body.ilike(like))).limit(30)).all()
    return render(request, "search.html", page_ctx(db, lang, q=q, results=results, prog_rev={v: k for k, v in content.PROGRAM_SLUGS.items()}))


@router.get(f"/{LANG_RE}/programme/{{key}}")
def programme(request: Request, lang: str, key: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    slug = content.PROGRAM_SLUGS.get(key)
    page, translated = get_page(db, slug, lang) if slug else (None, True)
    if not page:
        return render(request, "error.html", page_ctx(db, lang, code=404), status=404)
    return render(request, "page.html", page_ctx(db, lang, page=page, translated=translated, items=None))


LISTINGS = {  # page -> (module, filtre public, colonnes affichées)
    "projets": ("projets", "public", ["titre", "programme", "pays", "statut", "description"]),
    "campagnes": ("campagnes", "public", ["titre", "programme", "statut"]),
    "evenements": ("evenements", "public", ["titre", "date_evenement", "lieu", "description"]),
    "antennes": ("antennes", None, ["nom", "pays", "ville", "statut", "enregistrement_legal", "description"]),
    "actualites": ("communications", "actualite", ["titre", "date_prevue", "contenu"]),
}


@router.get(f"/{LANG_RE}/{{slug}}")
def page(request: Request, lang: str, slug: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    if slug.startswith("prog-") or slug == "accueil":
        return RedirectResponse(f"/{lang}/", status_code=302)
    p, translated = get_page(db, slug, lang)
    if not p:
        return render(request, "error.html", page_ctx(db, lang, code=404), status=404)
    items = None
    if slug in LISTINGS:
        mod, flt, cols = LISTINGS[slug]
        M = MODELS[mod]
        stmt = select(M)
        if flt == "public":
            stmt = stmt.where(M.public.is_(True))
        elif flt == "actualite":
            stmt = stmt.where(M.canal == "site", M.statut == "publié")
        items = (cols, db.scalars(stmt.order_by(M.id.desc()).limit(100)).all())
    return render(request, "page.html", page_ctx(db, lang, page=p, translated=translated, items=items))


# ------------------------------------------------------------------ formulaires

def next_reference(db: Session, code: str) -> str:
    year = now().year
    name = f"{code}-{year}"
    seq = db.get(Sequence, name)
    if not seq:
        db.add(Sequence(name=name, value=0))
        db.flush()
    db.execute(update(Sequence).where(Sequence.name == name).values(value=Sequence.value + 1))
    value = db.get(Sequence, name, populate_existing=True).value
    return f"ADS-{code}-{year}-{value:05d}-{secrets.token_hex(2).upper()}"


@router.get(f"/{LANG_RE}/formulaire/{{key}}")
def form_get(request: Request, lang: str, key: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    form = FORM_BY_KEY.get(key)
    if not form:
        return render(request, "error.html", page_ctx(db, lang, code=404), status=404)
    return render(request, "form.html", page_ctx(db, lang, form=form, values={}, errors={}, ts=_signer.dumps(time.time())))


@router.post(f"/{LANG_RE}/formulaire/{{key}}")
async def form_post(request: Request, lang: str, key: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    form = FORM_BY_KEY.get(key)
    if not form:
        return render(request, "error.html", page_ctx(db, lang, code=404), status=404)
    fd = await request.form()
    check_csrf(request, fd.get("csrf"))
    raw = {k: fd.get(k) for k in fd.keys()}
    for k in fd.keys():
        if k.endswith("[]"):
            raw[k] = fd.getlist(k)

    # Anti-spam 1 : champ piège invisible ; 2 : délai minimal ; 3 : limite par heure
    spam = bool(fd.get("website"))
    try:
        started = float(_signer.loads(fd.get("ts", "")))
        spam = spam or (time.time() - started) < config.FORM_MIN_SECONDS
    except (BadSignature, ValueError, TypeError):
        spam = True
    if spam:
        # On répond comme si tout allait bien, sans rien enregistrer (ne pas renseigner les robots)
        return render(request, "thanks.html", page_ctx(db, lang, form=form, ref="—"))
    if rate_limited(db, "form", client_key(request), config.FORM_RATE_PER_HOUR, 60):
        return render(request, "form.html", page_ctx(db, lang, form=form, values=raw, errors={"_": "Trop de demandes. Réessayez dans une heure."},
                                                       ts=_signer.dumps(time.time())), status=429)

    data, errors = validate(form, raw)
    consent = raw.get("consent") == "on"
    if not consent:
        errors["consent"] = "Cette case est obligatoire."
    if errors:
        return render(request, "form.html", page_ctx(db, lang, form=form, values=raw, errors=errors, ts=_signer.dumps(time.time())), status=422)

    ref = next_reference(db, form.code)
    sub = Submission(reference=ref, form_type=form.key, confidential=form.confidential, lang=lang, data=data,
                     email=data.get("email", ""), consent=True, retention_until=now() + timedelta(days=form.retention_days))
    if form.key == "signalement" and data.get("anonyme"):
        sub.data = {**data, "nom": "", "email": ""}
        sub.email = ""
    db.add(sub)
    db.commit()
    mailer.queue_ack(db, sub.email, ref, form.title, lang)
    mailer.queue_internal(db, form, ref)
    mailer.flush(db)
    return render(request, "thanks.html", page_ctx(db, lang, form=form, ref=ref))
