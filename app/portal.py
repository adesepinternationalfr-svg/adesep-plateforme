"""Espaces personnels des adhérents et des bénévoles.

Ouverts uniquement sur invitation d'un administrateur. Chaque personne ne voit que sa propre situation.
Les données ne se modifient pas d'ici : une correction se demande par le formulaire « droits sur les données ».
"""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config
from .admin import _qr_svg, form_data
from .db import get_db
from .entities import MODELS
from .models import Cotisation, PortalAccount, now
from .public import ok_lang, page_ctx
from .security import audit, client_key, hash_password, hash_token, password_problem, rate_limited, verify_password
from .web import render

router = APIRouter()


def _go(url: str):
    return RedirectResponse(url, status_code=303)


def _account(request: Request, db: Session) -> PortalAccount | None:
    pid = request.session.get("portal_id")
    acc = db.get(PortalAccount, pid) if pid else None
    if acc and acc.active and acc.password_hash:
        return acc
    request.session.pop("portal_id", None)
    return None


def _locked(acc: PortalAccount) -> bool:
    return bool(acc.locked_until and acc.locked_until > now())


# ------------------------------------------------------------------ activation (lien d'invitation)

def _invited(db: Session, tok: str) -> PortalAccount | None:
    acc = db.scalar(select(PortalAccount).where(PortalAccount.invite_hash == hash_token(tok)))
    if acc and acc.active and acc.invite_expires and acc.invite_expires > now():
        return acc
    return None


@router.get("/espace/activation/{tok}")
def activation_page(request: Request, tok: str, db: Session = Depends(get_db)):
    acc = _invited(db, tok)
    return render(request, "espace/activation.html", page_ctx(db, "fr", acc=acc, error=""), status=200 if acc else 410, lang="fr")


@router.post("/espace/activation/{tok}")
async def activation(request: Request, tok: str, db: Session = Depends(get_db)):
    fd = await form_data(request)
    acc = _invited(db, tok)
    if not acc:
        return render(request, "espace/activation.html", page_ctx(db, "fr", acc=None, error=""), status=410, lang="fr")
    pw, pw2 = fd.get("password") or "", fd.get("password2") or ""
    err = "Les deux mots de passe ne sont pas identiques." if pw != pw2 else password_problem(pw)
    if err:
        return render(request, "espace/activation.html", page_ctx(db, "fr", acc=acc, error=err), status=422, lang="fr")
    acc.password_hash, acc.invite_hash, acc.invite_expires = hash_password(pw), "", None
    db.commit()
    audit(db, acc.email, "espace_activation", request=request)
    return _go("/fr/espace/connexion?ok=1")


# ------------------------------------------------------------------ connexion / déconnexion

@router.get("/{lang}/espace/connexion")
def login_page(request: Request, lang: str, ok: str = "", db: Session = Depends(get_db)):
    ok_lang(lang)
    return render(request, "espace/login.html", page_ctx(db, lang, error="", activated=bool(ok)))


@router.post("/{lang}/espace/connexion")
async def login(request: Request, lang: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    fd = await form_data(request)
    email = (fd.get("email") or "").strip().lower()
    generic = "Identifiants incorrects ou compte verrouillé."
    if rate_limited(db, "portal", client_key(request), 20, 15):
        return render(request, "espace/login.html", page_ctx(db, lang, error="Trop de tentatives. Réessayez dans 15 minutes.", activated=False), status=429)
    acc = db.scalar(select(PortalAccount).where(PortalAccount.email == email))
    if not acc or not acc.active or not acc.password_hash or _locked(acc) or not verify_password(fd.get("password") or "", acc.password_hash):
        if acc and acc.password_hash and not _locked(acc):
            acc.failed_logins += 1
            if acc.failed_logins >= config.LOGIN_MAX_ATTEMPTS:
                acc.locked_until, acc.failed_logins = now() + timedelta(minutes=config.LOGIN_LOCK_MINUTES), 0
            db.commit()
        audit(db, email, "espace_connexion_echec", request=request)
        return render(request, "espace/login.html", page_ctx(db, lang, error=generic, activated=False), status=401)
    acc.failed_logins, acc.last_login = 0, now()
    db.commit()
    for k in ("portal_id",):
        request.session.pop(k, None)
    request.session["portal_id"] = acc.id
    audit(db, acc.email, "espace_connexion", request=request)
    return _go(f"/{lang}/espace")


@router.post("/{lang}/espace/deconnexion")
async def logout(request: Request, lang: str):
    ok_lang(lang)
    await form_data(request)
    request.session.pop("portal_id", None)
    return _go(f"/{lang}/espace/connexion")


# ------------------------------------------------------------------ tableau de bord personnel

@router.get("/{lang}/espace")
def home(request: Request, lang: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    acc = _account(request, db)
    if not acc:
        return _go(f"/{lang}/espace/connexion")
    today = date.today()
    m = db.get(MODELS["membres"], acc.membre_id) if acc.membre_id else None
    b = db.get(MODELS["benevoles"], acc.benevole_id) if acc.benevole_id else None
    cotis = db.scalars(select(Cotisation).where(Cotisation.membre_id == m.id).order_by(Cotisation.annee.desc())).all() if m else []
    taches, evts = [], []
    if b:
        T = MODELS["taches"]
        taches = db.scalars(select(T).where(T.assigne_a == acc.email, T.statut != "terminée").order_by(T.echeance)).all()
    E = MODELS["evenements"]
    evts = db.scalars(select(E).where(E.public.is_(True), E.date_evenement >= today).order_by(E.date_evenement).limit(5)).all()
    return render(request, "espace/home.html", page_ctx(db, lang, acc=acc, m=m, b=b, cotis=cotis, taches=taches, evts=evts,
                                                         valid=bool(m and m.valide_jusqu and m.valide_jusqu >= today),
                                                         pw_msg=request.session.pop("pw_msg", None)))


@router.get("/{lang}/espace/carte")
def card(request: Request, lang: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    acc = _account(request, db)
    if not acc:
        return _go(f"/{lang}/espace/connexion")
    m = db.get(MODELS["membres"], acc.membre_id) if acc.membre_id else None
    if not m or not m.numero_adherent or not m.carte_token:
        return _go(f"/{lang}/espace")
    return render(request, "espace/carte.html", page_ctx(db, lang, m=m, qr=_qr_svg(f"{config.SITE_URL}/verif/{m.carte_token}"),
                                                         valid=bool(m.valide_jusqu and m.valide_jusqu >= date.today())))


@router.post("/{lang}/espace/mot-de-passe")
async def change_password(request: Request, lang: str, db: Session = Depends(get_db)):
    ok_lang(lang)
    fd = await form_data(request)
    acc = _account(request, db)
    if not acc:
        return _go(f"/{lang}/espace/connexion")
    old, new = fd.get("old") or "", fd.get("new") or ""
    if not verify_password(old, acc.password_hash):
        request.session["pw_msg"] = "Mot de passe actuel incorrect."
    elif (err := password_problem(new)):
        request.session["pw_msg"] = err
    else:
        acc.password_hash = hash_password(new)
        db.commit()
        audit(db, acc.email, "espace_mot_de_passe", request=request)
        request.session["pw_msg"] = "Mot de passe modifié."
    return _go(f"/{lang}/espace#securite")
