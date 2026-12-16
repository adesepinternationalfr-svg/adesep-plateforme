"""Espace de gestion privé."""
import csv
import io
import json
import secrets
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

import qrcode
import qrcode.image.svg
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse, Response, StreamingResponse
from markupsafe import Markup
from openpyxl import Workbook
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from . import backup, config, i18n, mailer
from .db import get_db
from .entities import ENTITIES, ENTITY_BY_KEY, MODELS
from .forms_def import FORM_BY_KEY, FORMS
from .models import (PortalAccount, ApiToken, Assemblee, AuditLog, Cotisation, DossierEvent, Outbox, Page, Presence, Resolution, Sequence,
                     Submission, Translation, User, now)
from .security import (ADMIN_ROLES_REQUIRING_2FA, FIN_VALIDATORS, ROLES, audit, can, check_csrf, client_key, hash_password, hash_token,
                       is_locked, new_totp_secret, password_problem, rate_limited, require, totp_uri, verify_password,
                       verify_totp)
from .web import render

router = APIRouter(prefix="/admin")
STATUSES = ["nouveau", "en cours", "en attente de réponse", "traité", "refusé", "archivé"]


def redirect(url: str):
    return RedirectResponse(url, status_code=303)


class Redirect(Exception):
    def __init__(self, url):
        self.url = url


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    uid = request.session.get("uid")
    user = db.get(User, uid) if uid else None
    if not user or not user.active:
        request.session.pop("uid", None)
        raise Redirect("/admin/connexion")
    if user.must_change_password and request.url.path != "/admin/mot-de-passe":
        raise Redirect("/admin/mot-de-passe")
    if user.role in ADMIN_ROLES_REQUIRING_2FA and not user.totp_enabled and request.url.path not in ("/admin/2fa/activer", "/admin/mot-de-passe"):
        raise Redirect("/admin/2fa/activer")
    return user


def arender(request, name, user, ctx=None, status=200):
    c = {"user": user, "ENTITIES": ENTITIES, "FORMS": FORMS}
    c.update(ctx or {})
    return render(request, f"admin/{name}", c, status=status, lang="fr")


async def form_data(request: Request) -> dict:
    fd = await request.form()
    check_csrf(request, fd.get("csrf"))
    return fd


# ------------------------------------------------------------------ connexion

@router.get("/connexion")
def login_page(request: Request):
    return render(request, "admin/login.html", {"error": ""}, lang="fr")


@router.post("/connexion")
async def login(request: Request, db: Session = Depends(get_db)):
    fd = await form_data(request)
    email = (fd.get("email") or "").strip().lower()
    pw = fd.get("password") or ""
    generic = "Identifiants incorrects ou compte verrouillé."
    if rate_limited(db, "login", client_key(request), 20, 15):
        return render(request, "admin/login.html", {"error": "Trop de tentatives. Réessayez dans 15 minutes."}, status=429, lang="fr")
    user = db.scalar(select(User).where(User.email == email))
    if not user or not user.active or is_locked(user) or not verify_password(pw, user.password_hash):
        if user and not is_locked(user):
            user.failed_logins += 1
            if user.failed_logins >= config.LOGIN_MAX_ATTEMPTS:
                user.locked_until = now() + timedelta(minutes=config.LOGIN_LOCK_MINUTES)
                user.failed_logins = 0
            db.commit()
        audit(db, email, "connexion_echec", request=request)
        return render(request, "admin/login.html", {"error": generic}, status=401, lang="fr")
    user.failed_logins = 0
    db.commit()
    request.session.clear()
    if user.totp_enabled:
        request.session["pending_uid"] = user.id
        return redirect("/admin/2fa")
    request.session["uid"] = user.id
    user.last_login = now()
    db.commit()
    audit(db, email, "connexion", request=request)
    return redirect("/admin/")


@router.get("/2fa")
def twofa_page(request: Request):
    if not request.session.get("pending_uid"):
        return redirect("/admin/connexion")
    return render(request, "admin/twofa.html", {"error": ""}, lang="fr")


@router.post("/2fa")
async def twofa(request: Request, db: Session = Depends(get_db)):
    fd = await form_data(request)
    uid = request.session.get("pending_uid")
    user = db.get(User, uid) if uid else None
    if not user:
        return redirect("/admin/connexion")
    if rate_limited(db, "2fa", str(uid), 10, 15) or not verify_totp(user.totp_secret, fd.get("code", "")):
        audit(db, user.email, "2fa_echec", request=request)
        return render(request, "admin/twofa.html", {"error": "Code invalide."}, status=401, lang="fr")
    request.session.clear()
    request.session["uid"] = user.id
    user.last_login = now()
    db.commit()
    audit(db, user.email, "connexion", detail="avec 2FA", request=request)
    return redirect("/admin/")


@router.get("/2fa/activer")
def twofa_setup_page(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not user.totp_secret or not user.totp_enabled:
        if not user.totp_secret:
            user.totp_secret = new_totp_secret()
            db.commit()
    img = qrcode.make(totp_uri(user), image_factory=qrcode.image.svg.SvgPathImage, box_size=8)
    svg = img.to_string(encoding="unicode")
    return arender(request, "twofa_setup.html", user, {"qr": Markup(svg), "secret": user.totp_secret, "error": ""})


@router.post("/2fa/activer")
async def twofa_setup(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    fd = await form_data(request)
    if not verify_totp(user.totp_secret, fd.get("code", "")):
        img = qrcode.make(totp_uri(user), image_factory=qrcode.image.svg.SvgPathImage, box_size=8)
        return arender(request, "twofa_setup.html", user, {"qr": Markup(img.to_string(encoding="unicode")), "secret": user.totp_secret, "error": "Code invalide, réessayez."}, 400)
    user.totp_enabled = True
    db.commit()
    audit(db, user.email, "2fa_activee", request=request)
    return redirect("/admin/")


@router.get("/mot-de-passe")
def pw_page(request: Request, user: User = Depends(current_user)):
    return arender(request, "password.html", user, {"error": ""})


@router.post("/mot-de-passe")
async def pw_change(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    fd = await form_data(request)
    if not verify_password(fd.get("current", ""), user.password_hash):
        return arender(request, "password.html", user, {"error": "Mot de passe actuel incorrect."}, 400)
    new = fd.get("new", "")
    prob = password_problem(new) or ("Les deux mots de passe diffèrent." if new != fd.get("confirm") else "")
    if prob:
        return arender(request, "password.html", user, {"error": prob}, 400)
    user.password_hash, user.must_change_password = hash_password(new), False
    db.commit()
    audit(db, user.email, "mot_de_passe_modifie", request=request)
    return redirect("/admin/")


@router.post("/deconnexion")
async def logout(request: Request, db: Session = Depends(get_db)):
    await form_data(request)
    request.session.clear()
    return redirect("/admin/connexion")


# ------------------------------------------------------------------ tableau de bord

@router.get("/")
def dashboard(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    counts = {}
    for e in ENTITIES:
        if can(user, e.key):
            counts[e.key] = db.scalar(select(func.count()).select_from(MODELS[e.key]))
    subs = []
    if can(user, "submissions"):
        stmt = select(Submission).order_by(Submission.id.desc()).limit(10)
        if not can(user, "confidential"):
            stmt = stmt.where(Submission.confidential.is_(False))
        subs = db.scalars(stmt).all()
    alerts = []
    today = date.today()
    if can(user, "subventions"):
        S = MODELS["subventions"]
        for s in db.scalars(select(S).where(S.date_limite.is_not(None), S.date_limite >= today, S.date_limite <= today + timedelta(days=30),
                                            S.statut.notin_(["déposé", "accordé", "refusé", "convention signée"]))):
            alerts.append(f"Appel « {s.intitule} » : date limite le {s.date_limite:%d/%m/%Y}")
    if can(user, "taches"):
        T = MODELS["taches"]
        for t in db.scalars(select(T).where(T.echeance.is_not(None), T.echeance < today, T.statut != "terminée")):
            alerts.append(f"Tâche en retard : « {t.titre} » ({t.assigne_a or 'non assignée'})")
    if can(user, "obligations"):
        O = MODELS["obligations"]
        q = select(O).where(O.echeance.is_not(None), O.echeance <= today + timedelta(days=30), O.statut.in_(["à faire", "en cours"]))
        if user.role == "resp_antenne":
            q = q.where(O.antenne_id == user.antenna_id)
        for o in db.scalars(q.order_by(O.echeance)):
            etat = "en retard depuis le" if o.echeance < today else "échéance le"
            alerts.append(f"Obligation « {o.intitule} » : {etat} {o.echeance:%d/%m/%Y}")
    if can(user, "personnel"):
        Pe = MODELS["personnel"]
        n_fin = db.scalar(select(func.count()).select_from(Pe).where(Pe.etat == "en poste", Pe.date_fin.is_not(None),
                                                                      Pe.date_fin >= today, Pe.date_fin <= today + timedelta(days=30)))
        if n_fin:
            alerts.append(f"{n_fin} contrat(s) ou mission(s) se terminant dans les 30 jours")
    if can(user, "subventions"):
        S = MODELS["subventions"]
        n_rev = db.scalar(select(func.count()).select_from(S).where(S.statut.in_(["repéré", "éligibilité à vérifier"]),
                                                                     or_(S.date_verification.is_(None), S.date_verification < today - timedelta(days=30))))
        if n_rev:
            alerts.append(f"Veille : {n_rev} appel(s) à (re)vérifier sur la source officielle")
    if can(user, "collectes"):
        C = MODELS["collectes"]
        for c in db.scalars(select(C).where(C.type == "alimentaire", C.statut.in_(["collecté", "trié"]), C.date_limite.is_not(None),
                                            C.date_limite <= today + timedelta(days=2))):
            alerts.append(f"Collecte « {c.donateur} » : produits alimentaires à date limite le {c.date_limite:%d/%m/%Y}")
    if can(user, "membres"):
        Mb = MODELS["membres"]
        n_exp = db.scalar(select(func.count()).select_from(Mb).where(Mb.statut == "validé", Mb.valide_jusqu.is_not(None), Mb.valide_jusqu < today))
        if n_exp:
            alerts.append(f"{n_exp} adhésion(s) expirée(s) : cotisation à renouveler")
    if can(user, "finances"):
        Fi = MODELS["finances"]
        n_val = db.scalar(select(func.count()).select_from(Fi).where(Fi.statut_validation == "à valider"))
        if n_val:
            alerts.append(f"{n_val} opération(s) financière(s) en attente de seconde validation")
    new_subs = db.scalar(select(func.count()).select_from(Submission).where(Submission.status == "nouveau")) if can(user, "submissions") else 0
    return arender(request, "dashboard.html", user, {"counts": counts, "subs": subs, "alerts": alerts, "new_subs": new_subs})


# ------------------------------------------------------------------ demandes reçues

def sub_query(user, ftype=None, status=None, q=None):
    stmt = select(Submission)
    if not can(user, "confidential"):
        stmt = stmt.where(Submission.confidential.is_(False))
    if ftype:
        stmt = stmt.where(Submission.form_type == ftype)
    if status:
        stmt = stmt.where(Submission.status == status)
    if q:
        stmt = stmt.where(or_(Submission.reference.ilike(f"%{q}%"), Submission.email.ilike(f"%{q}%")))
    return stmt.order_by(Submission.id.desc())


@router.get("/demandes")
def submissions(request: Request, type: str = "", status: str = "", q: str = "", user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "submissions")
    rows = db.scalars(sub_query(user, type, status, q).limit(500)).all()
    return arender(request, "submissions.html", user, {"rows": rows, "ftype": type, "status": status, "q": q, "STATUSES": STATUSES, "FORM_BY_KEY": FORM_BY_KEY})


@router.get("/demandes/export.{fmt}")
def submissions_export(request: Request, fmt: str, type: str = "", user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "submissions", "export")
    rows = db.scalars(sub_query(user, type)).all()
    keys = sorted({k for r in rows for k in (r.data or {}).keys()})
    header = ["reference", "formulaire", "statut", "date", "email", "assigne_a"] + keys
    data = [[r.reference, r.form_type, r.status, r.created_at.strftime("%Y-%m-%d %H:%M"), r.email, r.assigned_to]
            + [", ".join(v) if isinstance(v := (r.data or {}).get(k, ""), list) else v for k in keys] for r in rows]
    audit(db, user.email, "export", "demandes", f"{len(rows)} lignes {fmt}", request)
    return tabular(f"demandes_{type or 'toutes'}", header, data, fmt)


@router.get("/demandes/{sid}")
def submission(request: Request, sid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "submissions")
    s = db.get(Submission, sid)
    if not s or (s.confidential and not can(user, "confidential")):
        raise HTTPException(404)
    audit(db, user.email, "consultation", s.reference, request=request)
    users = db.scalars(select(User).where(User.active.is_(True))).all()
    return arender(request, "submission.html", user, {"s": s, "form": FORM_BY_KEY.get(s.form_type), "STATUSES": STATUSES, "users": users})


@router.post("/demandes/{sid}")
async def submission_update(request: Request, sid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "submissions", "edit")
    fd = await form_data(request)
    s = db.get(Submission, sid)
    if not s or (s.confidential and not can(user, "confidential", "edit")):
        raise HTTPException(404)
    if fd.get("action") == "supprimer":
        require(user, "submissions", "delete")
        ref = s.reference
        db.delete(s)
        db.commit()
        audit(db, user.email, "suppression", ref, "suppression définitive (RGPD)", request)
        return redirect("/admin/demandes")
    if fd.get("status") in STATUSES:
        s.status = fd.get("status")
    s.assigned_to = (fd.get("assigned_to") or "")[:255]
    s.internal_note = (fd.get("internal_note") or "")[:5000]
    db.commit()
    audit(db, user.email, "mise_a_jour", s.reference, f"statut={s.status} assigné={s.assigned_to}", request)
    if s.assigned_to and fd.get("notify"):
        mailer.queue(db, s.assigned_to, f"[ADESEP] Dossier {s.reference} qui vous est confié",
                     f"Le dossier {s.reference} vous a été confié.\n{config.SITE_URL}/admin/demandes/{s.id}")
        mailer.flush(db)
    if fd.get("convert") and s.form_type in CONVERT:
        target, mapping = CONVERT[s.form_type]
        require(user, target, "edit")
        M = MODELS[target]
        obj = M(created_by=user.email, **{dst: (s.data or {}).get(src, "") for dst, src in mapping.items()})
        if target == "membres":
            obj.statut = "en attente de validation"
        db.add(obj)
        db.commit()
        audit(db, user.email, "conversion", s.reference, f"→ {target} #{obj.id}", request)
        return redirect(f"/admin/m/{target}/{obj.id}")
    return redirect(f"/admin/demandes/{sid}")


CONVERT = {
    "adhesion": ("membres", {"nom": "nom", "prenom": "prenom", "email": "email", "telephone": "telephone", "pays": "pays", "ville": "ville"}),
    "benevolat": ("benevoles", {"nom": "nom", "prenom": "prenom", "email": "email", "competences": "competences", "langues": "langues", "disponibilites": "disponibilites", "zone": "pays"}),
    "partenariat": ("partenaires", {"organisation": "organisation", "pays": "pays", "contact": "nom", "email": "email", "site": "site", "notes": "proposition"}),
    "don_materiel": ("stocks", {"article": "description", "donateur": "nom", "entrepot": "localisation"}),
}


# ------------------------------------------------------------------ modules génériques

def scoped(stmt, M, e, user):
    if e.scoped_by_antenna and user.role == "resp_antenne":
        stmt = stmt.where(M.antenne_id == (user.antenna_id or -1))
    return stmt


def coerce(f, v):
    v = (v or "").strip() if not isinstance(v, bool) else v
    if f.type == "bool":
        return v in ("on", "1", "true", "oui", "Oui", True, "True")
    if v == "":
        return None if f.type in ("int", "money", "date") else ""
    if f.type == "int":
        return int(v)
    if f.type in ("money", "rate"):
        return Decimal(v.replace(",", ".").replace(" ", "").replace("\u202f", ""))
    if f.type == "date":
        return date.fromisoformat(v[:10])
    if f.type == "choice" and f.options and v not in f.options:
        raise ValueError("choix invalide")
    return v[:5000]


def entity_or_404(key):
    e = ENTITY_BY_KEY.get(key)
    if not e:
        raise HTTPException(404)
    return e, MODELS[key]


@router.get("/m/{key}")
def entity_list(request: Request, key: str, q: str = "", user: User = Depends(current_user), db: Session = Depends(get_db)):
    e, M = entity_or_404(key)
    require(user, key)
    stmt = scoped(select(M), M, e, user)
    if q:
        txt = [getattr(M, f.name).ilike(f"%{q}%") for f in e.fields if f.type in ("str", "email", "choice", "text")]
        stmt = stmt.where(or_(*txt))
    rows = db.scalars(stmt.order_by(M.id.desc()).limit(1000)).all()
    if e.sensitive:
        audit(db, user.email, "consultation_liste", key, request=request)
    return arender(request, "entity_list.html", user, {"e": e, "rows": rows, "q": q, "cols": [f for f in e.fields if f.in_list]})


@router.get("/m/{key}/nouveau")
def entity_new(request: Request, key: str, user: User = Depends(current_user)):
    e, M = entity_or_404(key)
    require(user, key, "edit")
    return arender(request, "entity_form.html", user, {"e": e, "obj": None, "errors": {}})


@router.get("/m/{key}/export.{fmt}")
def entity_export(request: Request, key: str, fmt: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e, M = entity_or_404(key)
    require(user, key, "export")
    rows = db.scalars(scoped(select(M), M, e, user).order_by(M.id)).all()
    header = ["id"] + [f.name for f in e.fields] + ["created_at"]
    data = [[r.id] + [getattr(r, f.name) for f in e.fields] + [r.created_at] for r in rows]
    audit(db, user.email, "export", key, f"{len(rows)} lignes {fmt}", request)
    return tabular(key, header, data, fmt)


@router.post("/m/{key}/import")
async def entity_import(request: Request, key: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e, M = entity_or_404(key)
    require(user, key, "edit")
    fd = await form_data(request)
    up = fd.get("file")
    if not up or not hasattr(up, "read"):
        return redirect(f"/admin/m/{key}")
    raw = (await up.read())[:5_000_000].decode("utf-8-sig", errors="replace")
    sample = raw[:2000]
    delim = ";" if sample.count(";") > sample.count(",") else ","
    reader = csv.DictReader(io.StringIO(raw), delimiter=delim)
    ok, errs = 0, []
    for i, row in enumerate(reader, start=2):
        try:
            vals = {f.name: coerce(f, row.get(f.name, "")) for f in e.fields if f.name in row}
            missing = [f.label for f in e.fields if f.required and not vals.get(f.name)]
            if missing:
                raise ValueError("manquant : " + ", ".join(missing))
            db.add(M(created_by=user.email, **vals))
            ok += 1
        except (ValueError, InvalidOperation) as ex:
            errs.append(f"Ligne {i} : {ex}")
    db.commit()
    audit(db, user.email, "import", key, f"{ok} lignes importées, {len(errs)} erreurs", request)
    request.session["flash"] = f"{ok} ligne(s) importée(s). " + (" ; ".join(errs[:10]) if errs else "")
    return redirect(f"/admin/m/{key}")


@router.get("/m/{key}/{oid}")
def entity_edit(request: Request, key: str, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e, M = entity_or_404(key)
    require(user, key)
    obj = db.scalar(scoped(select(M).where(M.id == oid), M, e, user))
    if not obj:
        raise HTTPException(404)
    extra = {"events": dossier_events(db, oid), "event_types": DOSSIER_EVENT_TYPES} if key == "dossiers" else {}
    if e.sensitive:
        audit(db, user.email, "consultation", f"{key}#{oid}", request=request)
    return arender(request, "entity_form.html", user, {"e": e, "obj": obj, "errors": {}, **extra})


@router.post("/m/{key}/nouveau")
async def entity_create(request: Request, key: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return await entity_save(request, key, None, user, db)


@router.post("/m/{key}/{oid}")
async def entity_update(request: Request, key: str, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return await entity_save(request, key, oid, user, db)


async def entity_save(request: Request, key: str, oid: int | None, user: User, db: Session):
    e, M = entity_or_404(key)
    fd = await form_data(request)
    obj = None
    if oid:
        obj = db.scalar(scoped(select(M).where(M.id == oid), M, e, user))
        if not obj:
            raise HTTPException(404)
    if fd.get("action") == "supprimer" and obj:
        require(user, key, "delete")
        db.delete(obj)
        db.commit()
        audit(db, user.email, "suppression", f"{key}#{oid}", request=request)
        return redirect(f"/admin/m/{key}")
    require(user, key, "edit")
    vals, errors = {}, {}
    for f in e.fields:
        if f.auto:
            continue
        try:
            vals[f.name] = coerce(f, fd.get(f.name, "" if f.type != "bool" else False))
            if f.required and vals[f.name] in (None, ""):
                errors[f.name] = "Champ obligatoire."
        except (ValueError, InvalidOperation):
            errors[f.name] = "Valeur invalide."
    if user.role == "resp_antenne" and e.scoped_by_antenna:
        vals["antenne_id"] = user.antenna_id
    errors.update(business_errors(key, vals))
    if key == "subventions" and not errors:
        conds = []
        if (vals.get("lien") or "").strip():
            conds.append(M.lien == vals["lien"].strip())
        if vals.get("intitule") and vals.get("financeur"):
            conds.append((func.lower(M.intitule) == vals["intitule"].strip().lower()) & (func.lower(M.financeur) == vals["financeur"].strip().lower()))
        if conds:
            dup = db.scalar(select(M.id).where(or_(*conds), M.id != (obj.id if obj else 0)).limit(1))
            if dup:
                errors["intitule"] = f"Doublon : cet appel est déjà enregistré (fiche n° {dup})."
    old_step = getattr(obj, "etape", None) if obj is not None else None
    if errors:
        return arender(request, "entity_form.html", user, {"e": e, "obj": obj, "errors": errors, "values": fd}, 422)
    if obj is None:
        obj = M(created_by=user.email, **vals)
        db.add(obj)
        action = "creation"
    else:
        for k, v in vals.items():
            setattr(obj, k, v)
        action = "modification"
    db.flush()
    after_save(db, key, obj, user, old_step)
    db.commit()
    audit(db, user.email, action, f"{key}#{obj.id}", request=request)
    if key == "taches" and obj.assigne_a and fd.get("notify"):
        mailer.queue(db, obj.assigne_a, f"[ADESEP] Tâche : {obj.titre}",
                     f"Une tâche vous est assignée : {obj.titre}\nÉchéance : {obj.echeance or 'non précisée'}\n{config.SITE_URL}/admin/m/taches/{obj.id}")
        mailer.flush(db)
    return redirect(f"/admin/m/{key}/{obj.id}")


def tabular(name: str, header: list, rows: list, fmt: str):
    stamp = datetime.now().strftime("%Y%m%d")
    if fmt == "csv":
        buf = io.StringIO()
        w = csv.writer(buf, delimiter=";")
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else v for v in r])
        return Response("﻿" + buf.getvalue(), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="{name}_{stamp}.csv"'})
    if fmt == "xlsx":
        wb = Workbook()
        ws = wb.active
        ws.title = name[:31]
        ws.append(header)
        for r in rows:
            ws.append([float(v) if isinstance(v, Decimal) else v for v in r])
        out = io.BytesIO()
        wb.save(out)
        return Response(out.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        headers={"Content-Disposition": f'attachment; filename="{name}_{stamp}.xlsx"'})
    raise HTTPException(404)


# ------------------------------------------------------------------ rapports

@router.get("/rapports")
def reports(request: Request, fmt: str = "", user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "projets", "export")
    P, F, A, S = MODELS["projets"], MODELS["finances"], MODELS["antennes"], MODELS["subventions"]
    by_country = db.execute(select(P.pays, func.count(), func.sum(P.budget_previsionnel), func.sum(P.depenses)).group_by(P.pays)).all()
    by_antenna = db.execute(select(A.nom, A.statut, func.count(P.id), func.sum(P.budget_previsionnel))
                            .join(P, P.antenne_id == A.id, isouter=True).group_by(A.id, A.nom, A.statut)).all()
    by_funder = db.execute(select(S.financeur, func.count(), func.sum(S.montant_demande)).group_by(S.financeur)).all()
    fin = []
    if can(user, "finances"):
        fin = db.execute(select(F.projet_id, F.sens, func.sum(F.montant)).group_by(F.projet_id, F.sens)).all()
    if fmt in ("csv", "xlsx"):
        rows = [["pays", p or "—", n, b, d] for p, n, b, d in by_country] + [["antenne", a, s, n, b] for a, s, n, b in by_antenna] \
            + [["financeur", f or "—", n, m, ""] for f, n, m in by_funder]
        return tabular("rapports", ["type", "cle", "nombre/statut", "montant 1", "montant 2"], rows, fmt)
    return arender(request, "reports.html", user, {"by_country": by_country, "by_antenna": by_antenna, "by_funder": by_funder, "fin": fin})


# ------------------------------------------------------------------ pages du site

@router.get("/pages")
def pages(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "pages")
    rows = db.scalars(select(Page).order_by(Page.section, Page.slug, Page.lang)).all()
    return arender(request, "pages.html", user, {"rows": rows})


@router.get("/pages/{slug}/{lang}")
def page_edit(request: Request, slug: str, lang: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "pages")
    if lang not in config.LANGS:
        raise HTTPException(404)
    p = db.scalar(select(Page).where(Page.slug == slug, Page.lang == lang))
    fr = db.scalar(select(Page).where(Page.slug == slug, Page.lang == "fr"))
    if not fr:
        raise HTTPException(404)
    return arender(request, "page_edit.html", user, {"p": p, "fr": fr, "plang": lang, "slug": slug})


@router.post("/pages/{slug}/{lang}")
async def page_save(request: Request, slug: str, lang: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "pages", "edit")
    fd = await form_data(request)
    if lang not in config.LANGS:
        raise HTTPException(404)
    p = db.scalar(select(Page).where(Page.slug == slug, Page.lang == lang))
    fr = db.scalar(select(Page).where(Page.slug == slug, Page.lang == "fr"))
    if not p:
        p = Page(slug=slug, lang=lang, section=fr.section if fr else "")
        db.add(p)
    p.title = (fd.get("title") or "")[:200]
    p.summary = fd.get("summary") or ""
    p.body = fd.get("body") or ""
    p.status = fd.get("status") if fd.get("status") in ("brouillon", "publie", "a_confirmer") else "brouillon"
    db.commit()
    audit(db, user.email, "page_modifiee", f"{slug}/{lang}", request=request)
    return redirect(f"/admin/pages/{slug}/{lang}")


# ------------------------------------------------------------------ traductions

@router.get("/traductions")
def translations(request: Request, lang: str = "en", user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "pages", "edit")
    if lang not in ("en", "so", "ar"):
        lang = "en"
    over = {t.key: t.value for t in db.scalars(select(Translation).where(Translation.lang == lang))}
    rows = [(k, over.get(k) or i18n.file_value(k, lang), k in over) for k in i18n.all_keys()]
    return arender(request, "translations.html", user, {"rows": rows, "tlang": lang})


@router.post("/traductions")
async def translations_save(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "pages", "edit")
    fd = await form_data(request)
    lang = fd.get("lang")
    if lang not in ("en", "so", "ar"):
        raise HTTPException(400)
    n = 0
    for k in i18n.all_keys():
        v = (fd.get("k::" + k) or "").strip()
        if v and v != i18n.file_value(k, lang):
            t = db.scalar(select(Translation).where(Translation.key == k, Translation.lang == lang)) or Translation(key=k, lang=lang, value="")
            t.value = v
            db.add(t)
            n += 1
    db.commit()
    i18n.reload_overrides()
    audit(db, user.email, "traductions", lang, f"{n} surcharges", request)
    return redirect(f"/admin/traductions?lang={lang}")


# ------------------------------------------------------------------ utilisateurs

@router.get("/utilisateurs")
def users(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "users")
    A = MODELS["antennes"]
    return arender(request, "users.html", user, {"rows": db.scalars(select(User).order_by(User.email)).all(),
                                                  "antennas": db.scalars(select(A)).all(), "temp": request.session.pop("temp_pw", None)})


@router.post("/utilisateurs")
async def users_save(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "users", "edit")
    fd = await form_data(request)
    role = fd.get("role")
    if role not in ROLES or (role == "super_admin" and user.role != "super_admin"):
        raise HTTPException(400, "Rôle non autorisé")
    uid = fd.get("uid")
    temp = None
    if uid:
        u = db.get(User, int(uid))
        if not u:
            raise HTTPException(404)
        if u.role == "super_admin" and user.role != "super_admin":
            raise HTTPException(403)
    else:
        email = (fd.get("email") or "").strip().lower()
        if not email or db.scalar(select(User).where(User.email == email)):
            request.session["temp_pw"] = "Adresse vide ou déjà utilisée."
            return redirect("/admin/utilisateurs")
        temp = secrets.token_urlsafe(12) + "aA1!"
        u = User(email=email, password_hash=hash_password(temp), must_change_password=True)
        db.add(u)
    u.full_name = (fd.get("full_name") or "")[:200]
    u.role = role
    u.antenna_id = int(fd.get("antenna_id")) if (fd.get("antenna_id") or "").isdigit() else None
    u.active = fd.get("active") == "on" if uid else True
    if uid and fd.get("reset") == "on":
        temp = secrets.token_urlsafe(12) + "aA1!"
        u.password_hash, u.must_change_password, u.totp_enabled, u.totp_secret = hash_password(temp), True, False, ""
    db.commit()
    audit(db, user.email, "utilisateur", u.email, f"rôle={role} actif={u.active}" + (" mot de passe réinitialisé" if temp else ""), request)
    if temp:
        request.session["temp_pw"] = f"Mot de passe provisoire pour {u.email} (affiché une seule fois) : {temp}"
    return redirect("/admin/utilisateurs")


# ------------------------------------------------------------------ journal, boîte d'envoi, sauvegardes, jetons API

@router.get("/journal")
def journal(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "audit")
    rows = db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(500)).all()
    return arender(request, "audit.html", user, {"rows": rows})


@router.get("/envois")
def outbox(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "submissions", "edit")
    rows = db.scalars(select(Outbox).order_by(Outbox.id.desc()).limit(300)).all()
    return arender(request, "outbox.html", user, {"rows": rows, "smtp": bool(config.SMTP_HOST)})


@router.post("/envois")
async def outbox_flush(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "submissions", "edit")
    await form_data(request)
    sent, err = mailer.flush(db, 200)
    request.session["flash"] = f"{sent} envoyé(s), {err} erreur(s)." if config.SMTP_HOST else "Messagerie non configurée (SMTP_HOST vide)."
    return redirect("/admin/envois")


@router.get("/sauvegarde")
def backup_page(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "backup")
    return arender(request, "backup.html", user, {"flash": request.session.pop("flash", "")})


@router.get("/sauvegarde/telecharger")
def backup_download(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "backup", "export")
    audit(db, user.email, "sauvegarde_telechargee", request=request)
    return Response(backup.dumps(db), media_type="application/json",
                    headers={"Content-Disposition": f'attachment; filename="adesep_sauvegarde_{datetime.now():%Y%m%d_%H%M}.json"'})


@router.post("/sauvegarde/restaurer")
async def backup_restore(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "backup", "delete")
    fd = await form_data(request)
    if fd.get("confirm") != "RESTAURER":
        request.session["flash"] = "Tapez RESTAURER pour confirmer."
        return redirect("/admin/sauvegarde")
    up = fd.get("file")
    try:
        data = json.loads((await up.read()).decode())
        me = user.email
        backup.restore(db, data)
        audit(db, me, "restauration", detail=data.get("created", ""), request=request)
        request.session.clear()
        return redirect("/admin/connexion")
    except Exception as ex:  # noqa: BLE001
        db.rollback()
        request.session["flash"] = f"Restauration impossible : {ex}"
        return redirect("/admin/sauvegarde")


@router.post("/retention")
async def retention(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "submissions", "delete")
    await form_data(request)
    n = purge_expired(db)
    audit(db, user.email, "purge_conservation", detail=f"{n} demandes supprimées", request=request)
    request.session["flash"] = f"{n} demande(s) arrivée(s) au terme de leur durée de conservation supprimée(s)."
    return redirect("/admin/demandes")


def purge_expired(db: Session) -> int:
    res = db.execute(delete(Submission).where(Submission.retention_until.is_not(None), Submission.retention_until < now()))
    db.commit()
    return res.rowcount or 0


@router.get("/api")
def tokens(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "settings")
    return arender(request, "tokens.html", user, {"rows": db.scalars(select(ApiToken)).all(), "new": request.session.pop("new_token", None)})


@router.post("/api")
async def tokens_save(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "settings", "edit")
    fd = await form_data(request)
    if fd.get("revoke"):
        t = db.get(ApiToken, int(fd.get("revoke")))
        if t:
            t.active = False
            db.commit()
            audit(db, user.email, "jeton_revoque", t.name, request=request)
    else:
        tok = "adsp_" + secrets.token_urlsafe(32)
        db.add(ApiToken(name=(fd.get("name") or "jeton")[:100], token_hash=hash_token(tok), created_by=user.email))
        db.commit()
        audit(db, user.email, "jeton_cree", fd.get("name") or "", request=request)
        request.session["new_token"] = tok
    return redirect("/admin/api")


# ------------------------------------------------------------------ règles métier après enregistrement

def next_seq(db: Session, name: str) -> int:
    seq = db.get(Sequence, name)
    if not seq:
        seq = Sequence(name=name, value=0)
        db.add(seq)
        db.flush()
    seq.value += 1
    db.flush()
    return seq.value


def business_errors(key: str, vals: dict) -> dict:
    err = {}
    if key == "dossiers" and (vals.get("etape") or "").startswith(("7", "8")) and not (vals.get("resultats") or "").strip():
        err["resultats"] = "Un dossier ne peut être clôturé ou archivé sans évaluation des résultats."
    if key == "dossiers" and vals.get("public") == "enfant" and (vals.get("etape") or "") >= "5" and not vals.get("autorisation_parentale"):
        err["autorisation_parentale"] = "Pour un enfant, l'autorisation parentale est obligatoire avant la mise en œuvre."
    if key == "expeditions" and vals.get("statut") in ("en transit", "dédouanement", "livré", "distribué"):
        if not vals.get("documents_douane"):
            err["documents_douane"] = "Un envoi ne peut partir sans documents douaniers prêts."
        elif not (vals.get("liste_colisage") or "").strip() or not (vals.get("facture_proforma") or "").strip():
            err["liste_colisage"] = "Référencez la liste de colisage et la facture pro forma (ou l'attestation de don) avant le départ."
    if key == "expeditions" and vals.get("statut") == "distribué" and not (vals.get("justificatif_reception") or "").strip():
        err["justificatif_reception"] = "Une distribution doit être justifiée par une preuve de réception."
    if key == "collectes" and vals.get("type") == "alimentaire" and vals.get("statut") == "redistribué":
        dl, td = vals.get("date_limite"), vals.get("type_date") or ""
        if not dl or not td:
            err["date_limite"] = "Indiquez la date limite et son type (DLC ou DDM) avant de redistribuer un produit alimentaire."
        elif td.startswith("DLC") and dl < date.today():
            err["date_limite"] = "DLC dépassée : ce produit ne peut pas être redistribué."
    if key == "partenaires" and vals.get("statut") == "convention signée":
        manque = [lbl for k, lbl in (("verif_existence", "existence légale"), ("verif_comptes", "comptes"), ("verif_sanctions", "listes de sanctions")) if not vals.get(k)]
        if manque:
            err["statut"] = "Vérifications à faire avant la convention : " + ", ".join(manque) + "."
        elif not (vals.get("convention_ref") or "").strip():
            err["convention_ref"] = "Référencez la convention signée."
    if key == "risques":
        for k in ("probabilite", "gravite"):
            if vals.get(k) is not None and not 1 <= vals[k] <= 5:
                err[k] = "Valeur de 1 à 5."
    return err


def after_save(db: Session, key: str, obj, user: User, old_step=None):
    if key == "dossiers":
        if not obj.numero:
            year = date.today().year
            obj.numero = f"ADS-D-{year}-{next_seq(db, f'dossier-{year}'):04d}"
            db.add(DossierEvent(dossier_id=obj.id, user_email=user.email, type="ouverture", texte=f"Dossier ouvert à l'étape « {obj.etape} »."))
        elif old_step != obj.etape:
            db.add(DossierEvent(dossier_id=obj.id, user_email=user.email, type="changement d'étape", texte=f"{old_step} → {obj.etape}"))
        if (obj.etape or "").startswith("7") and not obj.date_cloture:
            obj.date_cloture = date.today()
    if key == "risques" and obj.probabilite and obj.gravite:
        obj.criticite = obj.probabilite * obj.gravite
    if key == "membres" and obj.statut == "validé" and not obj.numero_adherent:
        year = date.today().year
        obj.numero_adherent = f"ADS-M-{year}-{next_seq(db, f'membre-{year}'):04d}"
        obj.carte_token = secrets.token_urlsafe(18)
        obj.valide_jusqu = obj.valide_jusqu or date(year, 12, 31)
    if key == "finances":
        rate = Decimal("1") if obj.devise == "EUR" else Decimal(str(obj.taux_change or 0))
        if obj.devise == "EUR":
            obj.taux_change = Decimal("1")
        new_amount = (Decimal(str(obj.montant_devise or 0)) * rate).quantize(Decimal("0.01"))
        changed = obj.montant is None or Decimal(str(obj.montant)) != new_amount
        obj.montant = new_amount
        if changed or not obj.statut_validation:
            if abs(new_amount) >= Decimal(str(config.FIN_DOUBLE_VALIDATION_EUR)):
                obj.statut_validation, obj.valide_par = "à valider", ""
            else:
                obj.statut_validation, obj.valide_par = "sous le seuil", ""


@router.get("/finances/export-comptable.csv")
def finance_accounting_export(request: Request, annee: int = 0, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Journal des opérations pour l'expert-comptable (format tableur, séparateur « ; »).
    Les opérations en attente de seconde validation sont exclues et comptées à part."""
    require(user, "finances", "export")
    F_ = MODELS["finances"]
    year = annee or date.today().year
    stmt = scoped(select(F_).where(F_.date_operation >= date(year, 1, 1), F_.date_operation <= date(year, 12, 31)),
                  F_, ENTITY_BY_KEY["finances"], user).order_by(F_.date_operation, F_.id)
    rows = db.scalars(stmt).all()
    out = io.StringIO()
    w = csv.writer(out, delimiter=";")
    w.writerow(["Date", "N° pièce", "Libellé", "Catégorie", "Débit (EUR)", "Crédit (EUR)", "Devise", "Montant en devise",
                "Taux de change", "Date du taux", "Projet", "Antenne", "Justificatif", "Rapproché", "Validation", "Validée par"])
    pending = 0
    for r in rows:
        if r.statut_validation == "à valider":
            pending += 1
            continue
        amt = f"{(r.montant or 0):.2f}".replace(".", ",")
        debit, credit = (amt, "") if r.sens == "dépense" else ("", amt)
        w.writerow([r.date_operation.strftime("%d/%m/%Y"), f"OP{r.id:06d}", r.libelle, r.categorie, debit, credit, r.devise,
                    f"{(r.montant_devise or 0):.2f}".replace(".", ","), str(r.taux_change or ""), r.date_change.strftime("%d/%m/%Y") if r.date_change else "",
                    r.projet_id or "", r.antenne_id or "", r.justificatif or "", "oui" if r.rapprochement else "non", r.statut_validation or "", r.valide_par or ""])
    if pending:
        w.writerow([])
        w.writerow([f"{pending} opération(s) exclue(s) : en attente de seconde validation."])
    audit(db, user.email, "export_comptable", f"finances {year}", f"{len(rows) - pending} lignes", request)
    return Response("\ufeff" + out.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="ADESEP_journal_{year}.csv"'})


@router.post("/finances/{oid}/valider")
async def finance_validate(request: Request, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "finances", "edit")
    await form_data(request)
    F_ = MODELS["finances"]
    obj = db.scalar(scoped(select(F_).where(F_.id == oid), F_, ENTITY_BY_KEY["finances"], user))
    if not obj:
        raise HTTPException(404)
    if user.role not in FIN_VALIDATORS:
        raise HTTPException(403, "Votre rôle ne permet pas de valider une opération.")
    if obj.created_by == user.email:
        request.session["flash"] = "Double validation : l'opération doit être validée par une autre personne que celle qui l'a saisie."
        return redirect(f"/admin/m/finances/{oid}")
    obj.statut_validation, obj.valide_par = "validé", user.email
    db.commit()
    audit(db, user.email, "validation_financiere", f"finances#{oid}", f"{obj.montant} €", request)
    return redirect(f"/admin/m/finances/{oid}")


# ------------------------------------------------------------------ adhérents : cotisations, carte, attestation

def member_or_404(db, oid):
    M = MODELS["membres"]
    m = db.get(M, oid)
    if not m:
        raise HTTPException(404)
    return m


@router.get("/membres/{oid}/cotisations")
def cotisations(request: Request, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "cotisations")
    m = member_or_404(db, oid)
    rows = db.scalars(select(Cotisation).where(Cotisation.membre_id == oid).order_by(Cotisation.annee.desc())).all()
    return arender(request, "cotisations.html", user, {"m": m, "rows": rows, "year": date.today().year})


@router.post("/membres/{oid}/cotisations")
async def cotisation_add(request: Request, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "cotisations", "edit")
    fd = await form_data(request)
    m = member_or_404(db, oid)
    try:
        annee = int(fd.get("annee"))
        montant = Decimal((fd.get("montant") or "").replace(",", "."))
        paid = date.fromisoformat(fd.get("date_paiement"))
        if not 2026 <= annee <= 2100 or montant < 0:
            raise ValueError
    except (TypeError, ValueError, InvalidOperation):
        request.session["flash"] = "Année, montant ou date invalide."
        return redirect(f"/admin/membres/{oid}/cotisations")
    db.add(Cotisation(membre_id=oid, annee=annee, montant=montant, devise=(fd.get("devise") or "EUR")[:5], date_paiement=paid,
                      mode=(fd.get("mode") or "")[:40], reference=(fd.get("reference") or "")[:120], created_by=user.email))
    end = date(annee, 12, 31)
    if not m.valide_jusqu or m.valide_jusqu < end:
        m.valide_jusqu = end
    if annee >= date.today().year:
        m.cotisation_payee = True
    db.commit()
    audit(db, user.email, "cotisation", f"membres#{oid}", f"{annee} : {montant}", request)
    return redirect(f"/admin/membres/{oid}/cotisations")


def _qr_svg(data: str) -> Markup:
    img = qrcode.make(data, image_factory=qrcode.image.svg.SvgPathImage, box_size=6, border=2)
    return Markup(img.to_string(encoding="unicode"))


@router.get("/membres/{oid}/carte")
def member_card(request: Request, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "membres")
    m = member_or_404(db, oid)
    if not m.numero_adherent or not m.carte_token:
        raise HTTPException(400, "La carte n'est disponible qu'après validation de l'adhésion.")
    audit(db, user.email, "carte_adherent", f"membres#{oid}", request=request)
    return arender(request, "member_card.html", user, {"m": m, "qr": _qr_svg(f"{config.SITE_URL}/verif/{m.carte_token}"),
                                                         "valid": m.valide_jusqu and m.valide_jusqu >= date.today()})


@router.get("/membres/{oid}/attestation")
def member_attestation(request: Request, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "membres")
    m = member_or_404(db, oid)
    if not m.numero_adherent:
        raise HTTPException(400, "Attestation disponible après validation de l'adhésion.")
    audit(db, user.email, "attestation_adhesion", f"membres#{oid}", request=request)
    return arender(request, "member_attestation.html", user, {"m": m, "today": date.today(), "qr": _qr_svg(f"{config.SITE_URL}/verif/{m.carte_token}")})


# ------------------------------------------------------------------ dossiers humanitaires : historique

DOSSIER_EVENT_TYPES = ["démarche", "correspondance", "appel", "rendez-vous", "recherche de solution", "partenaire sollicité", "décision", "note"]


@router.post("/dossiers/{oid}/evenement")
async def dossier_event(request: Request, oid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "dossiers", "edit")
    fd = await form_data(request)
    D = MODELS["dossiers"]
    d = db.scalar(scoped(select(D).where(D.id == oid), D, ENTITY_BY_KEY["dossiers"], user))
    if not d:
        raise HTTPException(404)
    typ = fd.get("type") if fd.get("type") in DOSSIER_EVENT_TYPES else "note"
    txt = (fd.get("texte") or "").strip()[:4000]
    if txt:
        db.add(DossierEvent(dossier_id=oid, user_email=user.email, type=typ, texte=txt))
        db.commit()
        audit(db, user.email, "dossier_historique", d.numero, typ, request)
    return redirect(f"/admin/m/dossiers/{oid}")


def dossier_events(db: Session, oid: int):
    return db.scalars(select(DossierEvent).where(DossierEvent.dossier_id == oid).order_by(DossierEvent.at.desc())).all()


# ------------------------------------------------------------------ assemblées générales et conseils

def eligible_voters(db: Session, a: Assemblee):
    """Statuts art. 16 : membres à jour de cotisation ; art. 6 d) : les membres d'honneur ne votent pas."""
    M = MODELS["membres"]
    day = a.date_reunion.date()
    return db.scalars(select(M).where(M.statut == "validé", M.valide_jusqu.is_not(None), M.valide_jusqu >= day,
                                      or_(M.type_adhesion.is_(None), M.type_adhesion != "membre d'honneur")).order_by(M.nom)).all()


def compute_result(r: Resolution, voters: int) -> str:
    """Art. 16 : majorité des présents ou représentés ; art. 17 et 18 : deux tiers (statuts, dissolution)."""
    if voters <= 0 or r.pour + r.contre + r.abstention == 0:
        return ""
    if r.majorite == "deux_tiers":
        return "adoptée" if r.pour * 3 >= voters * 2 else "rejetée"
    return "adoptée" if r.pour * 2 > voters else "rejetée"


def assembly_or_404(db, aid):
    a = db.get(Assemblee, aid)
    if not a:
        raise HTTPException(404)
    return a


@router.get("/assemblees")
def assemblies(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees")
    return arender(request, "assemblees.html", user, {"rows": db.scalars(select(Assemblee).order_by(Assemblee.date_reunion.desc())).all()})


@router.post("/assemblees")
async def assembly_create(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees", "edit")
    fd = await form_data(request)
    try:
        when = datetime.fromisoformat(fd.get("date_reunion"))
    except (TypeError, ValueError):
        request.session["flash"] = "Date invalide."
        return redirect("/admin/assemblees")
    typ = fd.get("type") if fd.get("type") in ("AGO", "AGE", "CA") else "AGO"
    a = Assemblee(type=typ, titre=(fd.get("titre") or typ)[:200], date_reunion=when, lieu=(fd.get("lieu") or "")[:200],
                  ordre_du_jour=(fd.get("ordre_du_jour") or "")[:5000], created_by=user.email)
    db.add(a)
    db.commit()
    audit(db, user.email, "assemblee_creee", f"{typ} #{a.id}", request=request)
    return redirect(f"/admin/assemblees/{a.id}")


@router.get("/assemblees/{aid}")
def assembly(request: Request, aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees")
    a = assembly_or_404(db, aid)
    voters = eligible_voters(db, a) if a.type != "CA" else []
    pres = {p.membre_id: p for p in db.scalars(select(Presence).where(Presence.assemblee_id == aid))}
    present = sum(1 for p in pres.values() if p.mode == "présent")
    represented = sum(1 for p in pres.values() if p.mode == "représenté")
    res = db.scalars(select(Resolution).where(Resolution.assemblee_id == aid).order_by(Resolution.ordre)).all()
    delay = (a.date_reunion - (a.convoquee_le or now())).days
    return arender(request, "assemblee.html", user, {"a": a, "voters": voters, "pres": pres, "present": present, "represented": represented,
                                                      "res": res, "delay": delay})


@router.post("/assemblees/{aid}/convoquer")
async def assembly_convene(request: Request, aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees", "edit")
    await form_data(request)
    a = assembly_or_404(db, aid)
    voters = eligible_voters(db, a) if a.type != "CA" else []
    n = 0
    for m in voters:
        if m.email:
            mailer.queue(db, m.email, f"Convocation — {a.titre} — {a.date_reunion:%d/%m/%Y}",
                         f"Madame, Monsieur,\n\nVous êtes convoqué(e) à : {a.titre}\nDate : {a.date_reunion:%d/%m/%Y à %H h %M}\nLieu : {a.lieu}\n\n"
                         f"Ordre du jour :\n{a.ordre_du_jour}\n\nSi vous ne pouvez pas être présent(e), vous pouvez donner procuration à un autre membre "
                         f"(deux procurations au maximum par personne, statuts art. 16).\n\nLe Président, ADESEP INTERNATIONAL")
            n += 1
    a.statut, a.convoquee_le = "convoquée", now()
    db.commit()
    mailer.flush(db)
    days = (a.date_reunion - a.convoquee_le).days
    audit(db, user.email, "convocation", f"{a.type} #{aid}", f"{n} convocation(s), délai {days} j", request)
    warn = " Attention : moins de 15 jours avant la réunion (statuts, art. 16)." if days < 15 and a.type != "CA" else ""
    request.session["flash"] = f"{n} convocation(s) préparée(s) dans la boîte d'envoi.{warn}"
    return redirect(f"/admin/assemblees/{aid}")


@router.post("/assemblees/{aid}/presences")
async def assembly_presence(request: Request, aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees", "edit")
    fd = await form_data(request)
    a = assembly_or_404(db, aid)
    voters = {m.id for m in eligible_voters(db, a)}
    entries = {}
    for mid in voters:
        mode = fd.get(f"mode_{mid}") or "absent"
        mand = fd.get(f"mand_{mid}")
        entries[mid] = (mode if mode in ("présent", "représenté", "absent") else "absent", int(mand) if mand and mand.isdigit() else None)
    errors = []
    counts = {}
    for mid, (mode, mand) in entries.items():
        if mode == "représenté":
            if mand not in voters or entries.get(mand, ("absent",))[0] != "présent":
                errors.append(f"Membre n° {mid} : le mandataire doit être un membre présent ayant le droit de vote.")
            counts[mand] = counts.get(mand, 0) + 1
    errors += [f"Le membre n° {k} détient {v} procurations (2 au maximum, statuts art. 16)." for k, v in counts.items() if k and v > 2]
    if errors:
        request.session["flash"] = " ".join(errors)
        return redirect(f"/admin/assemblees/{aid}")
    db.execute(delete(Presence).where(Presence.assemblee_id == aid))
    for mid, (mode, mand) in entries.items():
        db.add(Presence(assemblee_id=aid, membre_id=mid, mode=mode, mandataire_id=mand if mode == "représenté" else None))
    db.commit()
    audit(db, user.email, "feuille_presence", f"{a.type} #{aid}", request=request)
    return redirect(f"/admin/assemblees/{aid}")


@router.post("/assemblees/{aid}/resolutions")
async def assembly_resolution(request: Request, aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees", "edit")
    fd = await form_data(request)
    a = assembly_or_404(db, aid)
    pres = db.scalars(select(Presence).where(Presence.assemblee_id == aid, Presence.mode.in_(["présent", "représenté"]))).all()
    voters = len(pres) if a.type != "CA" else int(fd.get("votants") or 0)
    try:
        pour, contre, abst = (int(fd.get(k) or 0) for k in ("pour", "contre", "abstention"))
    except ValueError:
        pour = contre = abst = -1
    if min(pour, contre, abst) < 0 or pour + contre + abst > voters:
        request.session["flash"] = f"Votes incohérents : le total ne peut dépasser {voters} votant(s) présents ou représentés."
        return redirect(f"/admin/assemblees/{aid}")
    maj = "deux_tiers" if fd.get("majorite") == "deux_tiers" else "simple"
    n = db.scalar(select(func.count()).select_from(Resolution).where(Resolution.assemblee_id == aid)) + 1
    r = Resolution(assemblee_id=aid, ordre=n, texte=(fd.get("texte") or "")[:3000], majorite=maj, pour=pour, contre=contre, abstention=abst)
    r.resultat = compute_result(r, voters)
    db.add(r)
    if a.statut in ("préparation", "convoquée"):
        a.statut = "tenue"
    db.commit()
    audit(db, user.email, "resolution", f"{a.type} #{aid}", f"{r.resultat} ({pour}/{contre}/{abst} sur {voters})", request)
    return redirect(f"/admin/assemblees/{aid}")


@router.post("/assemblees/{aid}/notes")
async def assembly_notes(request: Request, aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees", "edit")
    fd = await form_data(request)
    a = assembly_or_404(db, aid)
    a.pv_notes = (fd.get("pv_notes") or "")[:20000]
    if fd.get("statut") in ("préparation", "convoquée", "tenue", "PV signé"):
        a.statut = fd.get("statut")
    db.commit()
    return redirect(f"/admin/assemblees/{aid}")


@router.get("/assemblees/{aid}/pv")
def assembly_minutes(request: Request, aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "assemblees")
    a = assembly_or_404(db, aid)
    pres = db.scalars(select(Presence).where(Presence.assemblee_id == aid)).all()
    M = MODELS["membres"]
    names = {m.id: f"{m.prenom} {m.nom}" for m in db.scalars(select(M).where(M.id.in_([p.membre_id for p in pres] or [0])))}
    res = db.scalars(select(Resolution).where(Resolution.assemblee_id == aid).order_by(Resolution.ordre)).all()
    return arender(request, "assemblee_pv.html", user, {"a": a, "pres": pres, "names": names, "res": res,
                                                         "present": [p for p in pres if p.mode == "présent"],
                                                         "represented": [p for p in pres if p.mode == "représenté"]})


@router.get("/registre-membres")
def members_register(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    require(user, "membres")
    M = MODELS["membres"]
    rows = db.scalars(select(M).where(M.numero_adherent.is_not(None)).order_by(M.numero_adherent)).all()
    audit(db, user.email, "registre_membres", request=request)
    return arender(request, "registre.html", user, {"rows": rows, "today": date.today()})


# ------------------------------------------------------------------ espaces personnels : invitations

INVITE_DAYS = 7


@router.get("/espaces")
def portal_accounts(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not (can(user, "membres", "edit") or can(user, "benevoles", "edit")):
        raise HTTPException(403)
    rows = db.scalars(select(PortalAccount).order_by(PortalAccount.id.desc())).all()
    return arender(request, "espaces.html", user, {"rows": rows, "now": now(), "new": request.session.pop("new_invite", None),
                                                    "msg": request.session.pop("espace_msg", None)})


@router.post("/espaces")
async def portal_accounts_save(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    fd = await form_data(request)
    if fd.get("toggle"):
        acc = db.get(PortalAccount, int(fd["toggle"]))
        module = "membres" if acc and acc.membre_id else "benevoles"
        require(user, module, "edit")
        if acc:
            acc.active = not acc.active
            db.commit()
            audit(db, user.email, "espace_active" if acc.active else "espace_desactive", acc.email, request=request)
        return redirect("/admin/espaces")
    kind = fd.get("kind")
    if kind not in ("membres", "benevoles"):
        raise HTTPException(400)
    require(user, kind, "edit")
    try:
        oid = int(fd.get("oid") or 0)
    except ValueError:
        oid = 0
    person = db.get(MODELS[kind], oid)
    email = (getattr(person, "email", "") or "").strip().lower() if person else ""
    if not person or not email:
        request.session["espace_msg"] = "Fiche introuvable ou sans adresse e-mail : complétez d'abord la fiche."
        return redirect("/admin/espaces")
    if kind == "membres" and person.statut != "validé":
        request.session["espace_msg"] = "Un espace adhérent n'est ouvert qu'après validation de l'adhésion."
        return redirect("/admin/espaces")
    acc = db.scalar(select(PortalAccount).where(PortalAccount.email == email))
    if not acc:
        acc = PortalAccount(email=email, created_by=user.email)
        db.add(acc)
    if kind == "membres":
        acc.membre_id = person.id
    else:
        acc.benevole_id = person.id
    tok = secrets.token_urlsafe(32)
    acc.invite_hash, acc.invite_expires, acc.active = hash_token(tok), now() + timedelta(days=INVITE_DAYS), True
    db.commit()
    link = f"{config.SITE_URL}/espace/activation/{tok}"
    mailer.queue(db, email, "ADESEP INTERNATIONAL : activez votre espace personnel",
                 f"Bonjour,\n\nUn espace personnel vient d'être ouvert pour vous sur le site d'ADESEP INTERNATIONAL.\n"
                 f"Pour choisir votre mot de passe, ouvrez ce lien (valable {INVITE_DAYS} jours, utilisable une seule fois) :\n{link}\n\n"
                 f"Si vous n'êtes pas à l'origine de cette démarche, ignorez ce message.\n")
    audit(db, user.email, "espace_invitation", f"{kind}#{person.id}", request=request)
    request.session["new_invite"] = {"email": email, "link": link}
    return redirect("/admin/espaces")
