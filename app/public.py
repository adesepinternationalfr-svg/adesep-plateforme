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
    if lang != "fr":
        titles.update({p.slug: p.title for p in db.scalars(select(Page).where(Page.lang == lang, Page.status != "brouillon"))})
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


@router.get("/sw.js")
def service_worker():
    from pathlib import Path as _P
    return Response((_P(__file__).parent / "static" / "js" / "sw.js").read_text(), media_type="application/javascript",
                    headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"})


@router.get("/manifest.webmanifest")
def manifest():
    from pathlib import Path as _P
    return Response((_P(__file__).parent / "static" / "manifest.webmanifest").read_text(), media_type="application/manifest+json")


@router.get("/verif/{token}")
def verify_card(request: Request, token: str, db: Session = Depends(get_db)):
    """Vérification publique d'une carte : numéro et validité seulement, aucune donnée personnelle."""
    from datetime import date as _d
    M = MODELS["membres"]
    m = db.scalar(select(M).where(M.carte_token == token[:64], M.statut == "validé")) if len(token) >= 16 else None
    ok = bool(m and m.valide_jusqu and m.valide_jusqu >= _d.today())
    return render(request, "verif.html", page_ctx(db, "fr", m=m, ok=ok), lang="fr")


@router.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    return f"User-agent: *\nDisallow: /admin\nDisallow: /api\nDisallow: /espace/\nDisallow: /*/espace/\nDisallow: /*/formulaire/\nDisallow: /verif/\nSitemap: {config.SITE_URL}/sitemap.xml\n"


@router.get("/sitemap.xml")
def sitemap(db: Session = Depends(get_db)):
    urls = []
    slugs = [p.slug for p in db.scalars(select(Page).where(Page.lang == "fr", Page.status != "brouillon"))]
    for lang in config.LANGS:
        urls.append(f"{config.SITE_URL}/{lang}/")
        urls += [f"{config.SITE_URL}/{lang}/{s}" for s in slugs if s not in ("accueil", "hors-connexion") and not s.startswith("prog-")]
        urls += [f"{config.SITE_URL}/{lang}/programme/{k}" for k in content.PROGRAM_SLUGS]
        urls += [f"{config.SITE_URL}/{lang}/activite/{v[0]}" for v in content.VISUELS_FR + content.VISUELS_INT]
    body = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>',
                    media_type="application/xml")


@router.get(f"/{LANG_RE}/")
def home(request: Request, lang: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    request.session["lang"] = lang
    page, _ = get_page(db, "accueil", lang)
    progs = [(k, get_page(db, slug, lang)[0]) for k, slug in content.PROGRAM_SLUGS.items()]
    return render(request, "home.html", page_ctx(db, lang, page=page, progs=progs, poles=content.POLES,
                                                   vis_fr=content.VISUELS_FR, vis_int=content.VISUELS_INT, program_logos=content.PROGRAM_LOGOS))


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
    return render(request, "page.html", page_ctx(db, lang, page=page, translated=translated, items=None,
                                                 prog_logo=content.PROGRAM_LOGOS.get(key)))


LISTINGS = {  # page -> (module, filtre public, colonnes affichées)
    "projets": ("projets", "public", ["titre", "programme", "pays", "statut", "description"]),
    "campagnes": ("campagnes", "public", ["titre", "programme", "statut"]),
    "evenements": ("evenements", "public", ["titre", "date_evenement", "lieu", "description"]),
    "antennes": ("antennes", None, ["nom", "pays", "ville", "statut", "enregistrement_legal", "description"]),
    "actualites": ("communications", "actualite", ["titre", "date_prevue", "contenu"]),
}


def impact_data(db: Session) -> dict:
    """Chiffres agrégés, jamais nominatifs. Séparation stricte réalisé / objectif."""
    from sqlalchemy import func
    P, B, Bn, S, C, I = (MODELS[k] for k in ("projets", "benevoles", "beneficiaires", "stocks", "campagnes", "indicateurs"))
    n_benef = db.scalar(select(func.count()).select_from(Bn).where(Bn.statut.in_(["suivi", "clos"]))) or 0
    return {
        "projets": db.execute(select(P.statut, func.count()).group_by(P.statut)).all(),
        "benevoles": db.scalar(select(func.count()).select_from(B).where(B.statut == "actif")) or 0,
        "beneficiaires": n_benef if n_benef >= 5 else None,  # sous 5 : non publié (risque de réidentification)
        "materiel": db.scalar(select(func.coalesce(func.sum(S.quantite), 0)).where(S.statut == "distribué")) or 0,
        "collecte": db.scalar(select(func.coalesce(func.sum(C.collecte_eur), 0)).where(C.public.is_(True))) or 0,
        "objectif": db.scalar(select(func.coalesce(func.sum(C.objectif_eur), 0)).where(C.public.is_(True))) or 0,
        "indicateurs": db.execute(select(I.nom, I.periode, I.cible, I.realise, P.titre).join(P, P.id == I.projet_id)
                                  .where(P.public.is_(True)).order_by(P.titre)).all(),
    }


_alert_cache = {"time": 0, "items": []}
from threading import Lock
_alert_lock = Lock()

@router.get(f"/{LANG_RE}/alertes-mondiales")
def world_alerts(lang: str):
    """Public GDACS feed, cached; no personal data or user-controlled URLs."""
    from urllib.request import urlopen, Request as URLRequest
    from urllib.parse import urlparse
    from xml.etree import ElementTree
    ok_lang(lang)
    with _alert_lock:
        if time.monotonic() - _alert_cache["time"] < 900:
            return {"items": _alert_cache["items"], "stale": False}
        try:
            with urlopen(URLRequest("https://www.gdacs.org/xml/rss.xml", headers={"User-Agent": "ADESEP humanitarian observatory"}), timeout=8) as response:
                raw = response.read(2000001)
            if len(raw) > 2000000 or b"<!DOCTYPE" in raw.upper():
                raise ValueError("Invalid feed")
            root = ElementTree.fromstring(raw)
            items = []
            for item in root.findall(".//item")[:25]:
                link = item.findtext("link", "")
                parsed = urlparse(link)
                if parsed.scheme != "https" or parsed.hostname not in ("gdacs.org", "www.gdacs.org"):
                    continue
                lat = item.findtext("{http://www.w3.org/2003/01/geo/wgs84_pos#}lat")
                lon = item.findtext("{http://www.w3.org/2003/01/geo/wgs84_pos#}long")
                point = item.findtext("{http://www.georss.org/georss}point", "").split()
                if len(point) == 2 and (lat is None or lon is None):
                    lat, lon = point
                try:
                    lat, lon = float(lat), float(lon)
                    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                        lat = lon = None
                except (TypeError, ValueError):
                    lat = lon = None
                items.append({"title": item.findtext("title", "")[:400], "date": item.findtext("pubDate", "")[:100], "link": link, "source": "GDACS", "lat": lat, "lon": lon})
            _alert_cache.update(time=time.monotonic(), items=items)
            return {"items": items, "stale": False}
        except Exception:
            return {"items": _alert_cache["items"], "stale": True}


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
    impact = impact_data(db) if slug == "impact" else None
    carte = carte_data(db) if slug == "antennes" else None
    return render(request, "page.html", page_ctx(db, lang, page=p, translated=translated, items=items, impact=impact, carte=carte))


def carte_data(db: Session) -> dict:
    """Implantations placées sur la carte. Le statut affiché vient de la base : aucune antenne n'est dite
    enregistrée sans justificatif référencé."""
    A = MODELS["antennes"]
    pins = {"vue": [], "corne": []}
    for a in db.scalars(select(A).order_by(A.id)):
        pos = content.CARTE_VILLES.get((a.ville or "").strip())
        if not pos:
            continue
        legal = bool(a.enregistrement_legal and (a.justificatif or "").strip())
        pins[pos[0]].append({"id": a.id, "x": pos[1], "y": pos[2], "nom": a.nom, "pays": a.pays, "ville": a.ville,
                             "statut": a.statut, "legal": legal, "description": a.description or ""})
    return pins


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


NATIONAL_DETAILS = {
  "fr_orientation": [
    "Rendre les services essentiels accessibles à tous.",
    "Faciliter l'accès aux droits et prévenir l'isolement.",
    "Personnes isolées, nouveaux arrivants et familles.",
    "Écoute, information et orientation vers les services compétents.",
    "Services sociaux, associations et collectivités.",
    "Orientations réalisées et suites connues."
  ],
  "fr_administratif": [
    "Permettre à chacun de comprendre ses démarches.",
    "Renforcer l'autonomie administrative.",
    "Personnes confrontées aux difficultés administratives ou numériques.",
    "Aide à la compréhension des courriers, formulaires et dossiers, sans conseil juridique réglementé.",
    "France Services et acteurs de l'accès aux droits.",
    "Démarches accompagnées et autonomie acquise."
  ],
  "fr_alphabetisation": [
    "Favoriser l'autonomie par la maîtrise de la langue.",
    "Développer la lecture, l'écriture et la communication quotidienne.",
    "Adultes et jeunes selon les dispositifs adaptés.",
    "Ateliers de français et alphabétisation, exercices pratiques.",
    "Associations linguistiques et organismes de formation.",
    "Participation et progression des apprentissages."
  ],
  "fr_emploi": [
    "Favoriser une insertion professionnelle durable.",
    "Renforcer les compétences de recherche d'emploi.",
    "Demandeurs d'emploi et personnes éloignées du marché du travail.",
    "CV, lettres, préparation aux entretiens et orientation vers la formation.",
    "France Travail, missions locales et employeurs.",
    "Candidatures accompagnées et parcours d'insertion."
  ],
  "fr_autisme": [
    "Construire une société inclusive pour les personnes autistes.",
    "Réduire l'isolement des familles et faciliter l'accès aux ressources.",
    "Personnes autistes et proches aidants.",
    "Écoute, information et orientation vers les professionnels qualifiés, sans diagnostic ni soin.",
    "Associations spécialisées et structures médico-sociales.",
    "Familles orientées et besoins identifiés."
  ],
  "fr_sante": [
    "Promouvoir une santé accessible et la prévention.",
    "Améliorer la compréhension des messages de santé.",
    "Familles et personnes vulnérables.",
    "Sensibilisation à l'hygiène, au dépistage et à la vaccination selon les recommandations officielles, sans acte médical.",
    "Professionnels de santé et organismes de prévention.",
    "Participants sensibilisés et orientations."
  ],
  "fr_couture": [
    "Faire de l'apprentissage pratique un levier d'autonomie.",
    "Développer les savoir-faire et favoriser l'insertion.",
    "Personnes souhaitant apprendre la couture.",
    "Ateliers progressifs, réparation textile et orientation professionnelle.",
    "Artisans, associations et organismes de formation.",
    "Participation et compétences acquises."
  ],
  "fr_proprete": [
    "Améliorer le cadre de vie par l'engagement citoyen.",
    "Sensibiliser au tri et à la réduction des déchets.",
    "Habitants et bénévoles.",
    "Actions collectives de propreté avec autorisations et équipements adaptés.",
    "Collectivités et associations environnementales.",
    "Participants, actions et déchets collectés."
  ]
}

NATIONAL_DETAILS.update({
  "int_education": [
    "Un accès équitable à l’éducation.",
    "Renforcer les apprentissages des femmes, filles et jeunes.",
    "Enfants, jeunes et adultes éloignés de l’éducation.",
    "Alphabétisation, soutien scolaire, formation des éducateurs et bibliothèques communautaires.",
    "Écoles, associations et organismes éducatifs.",
    "Participation et progression des apprentissages."
  ],
  "int_sante": [
    "Une meilleure santé pour les communautés.",
    "Prévenir les maladies et faciliter l’accès aux soins.",
    "Mères, enfants et populations vulnérables.",
    "Sensibilisation, nutrition et orientation vers les professionnels habilités.",
    "Hôpitaux et organismes de santé.",
    "Personnes sensibilisées et orientées."
  ],
  "int_eau": [
    "Un accès durable à l’eau et à l’hygiène.",
    "Réduire les risques sanitaires.",
    "Communautés ayant un accès insuffisant à l’eau.",
    "Études des besoins, sensibilisation, équipements et assainissement selon faisabilité.",
    "Collectivités et spécialistes de l’eau.",
    "Accès amélioré et équipements fonctionnels."
  ],
  "int_agriculture": [
    "Des communautés rurales plus résilientes.",
    "Renforcer la sécurité alimentaire et les compétences agricoles.",
    "Agriculteurs, éleveurs et familles rurales.",
    "Formation, pratiques durables et appui aux filières locales.",
    "Coopératives et spécialistes agricoles.",
    "Participants formés et pratiques adoptées."
  ],
  "int_peche": [
    "Une économie maritime durable.",
    "Soutenir les moyens de subsistance des communautés côtières.",
    "Pêcheurs artisanaux et acteurs locaux.",
    "Formation à la sécurité, conservation et valorisation durable des produits, sous réserve des autorisations.",
    "Coopératives et organismes maritimes.",
    "Participants formés et projets évalués."
  ],
  "int_entrepreneuriat": [
    "Une autonomie économique inclusive.",
    "Développer les compétences entrepreneuriales.",
    "Femmes, jeunes et personnes vulnérables.",
    "Formation, accompagnement de projets et orientation vers les organismes de financement autorisés.",
    "Coopératives et organismes de formation.",
    "Projets accompagnés et parcours suivis."
  ],
  "int_formation": [
    "Des perspectives professionnelles pour les jeunes.",
    "Développer les compétences adaptées aux besoins locaux.",
    "Jeunes et demandeurs d’emploi.",
    "Formation professionnelle, orientation et rapprochement avec les employeurs.",
    "Établissements de formation et entreprises.",
    "Formations suivies et insertions documentées."
  ],
  "int_humanitaire": [
    "Une aide digne et impartiale.",
    "Répondre aux besoins essentiels selon les capacités disponibles.",
    "Populations touchées par les crises.",
    "Évaluation des besoins, recherche de ressources et coordination de l’aide avec les acteurs habilités.",
    "ONG et institutions humanitaires.",
    "Aide effectivement distribuée et besoins couverts."
  ],
  "int_handicap": [
    "Une société accessible et inclusive.",
    "Faciliter l’accès aux services et soutenir les aidants.",
    "Personnes handicapées et familles.",
    "Orientation, sensibilisation, équipements adaptés et accompagnement vers les professionnels.",
    "Associations spécialisées et centres de rééducation.",
    "Personnes accompagnées et équipements remis."
  ],
  "int_environnement": [
    "Des territoires résilients face au climat.",
    "Préserver les ressources et renforcer la sensibilisation.",
    "Communautés locales et jeunes.",
    "Reboisement adapté, gestion des ressources et éducation environnementale.",
    "Collectivités et spécialistes environnementaux.",
    "Actions réalisées et suivi des plantations."
  ]
})

@router.get(f"/{LANG_RE}/activite/{{key}}")
def national_activity(request: Request, lang: str, key: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    activity = next((v for v in content.VISUELS_FR + content.VISUELS_INT if v[0] == key), None)
    if not activity or key not in NATIONAL_DETAILS:
        return render(request, "error.html", page_ctx(db, lang, code=404), status=404)
    from types import SimpleNamespace
    labels = ["Vision", "Objectifs", "Publics concernés", "Actions envisagées", "Partenaires recherchés", "Indicateurs de suivi"]
    body = "![Illustration de l’activité](/static/img/programmes/" + key + ".jpg)\n\n> Orientations proposées, sous réserve de validation, de moyens et de partenariats confirmés.\n\n" + "\n\n".join("## " + label + "\n" + value for label, value in zip(labels, NATIONAL_DETAILS[key])) + "\n\n[Contacter l’association](/{lang}/formulaire/contact) · [Retour aux activités](/{lang}/#national)"
    p = SimpleNamespace(title=activity[1], summary=activity[2], body=body, lang="fr", status="publie", slug="activite/" + key)
    return render(request, "page.html", page_ctx(db, lang, page=p, translated=(lang == "fr"), items=None))
