"""API REST en lecture (v1) pour NEXUS 17, Power BI ou Excel. Authentification par jeton Bearer.

Documentation interactive : /api/docs
"""
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .db import get_db
from .entities import ENTITY_BY_KEY, MODELS
from .models import ApiToken, Submission
from .security import hash_token

router = APIRouter(prefix="/api/v1", tags=["API v1"])
# Modules jamais exposés par l'API (données personnelles renforcées)
API_EXCLUDED = {"beneficiaires", "donateurs", "membres", "benevoles", "personnel"}


def token_auth(authorization: str = Header(default="")) -> ApiToken:
    from .db import SessionLocal
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Jeton manquant")
    with SessionLocal() as db:
        t = db.scalar(select(ApiToken).where(ApiToken.token_hash == hash_token(authorization[7:].strip()), ApiToken.active.is_(True)))
    if not t:
        raise HTTPException(401, "Jeton invalide")
    return t


def _json(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, date):
        return v.isoformat()
    return v


@router.get("/modules", summary="Liste des modules exposés")
def modules(_: ApiToken = Depends(token_auth)):
    return [{"key": k, "label": e.label, "fields": [f.name for f in e.fields]} for k, e in ENTITY_BY_KEY.items() if k not in API_EXCLUDED]


@router.get("/modules/{key}", summary="Enregistrements d'un module (pagination)")
def records(key: str, limit: int = Query(100, le=1000), offset: int = 0, _: ApiToken = Depends(token_auth), db: Session = Depends(get_db)):
    e = ENTITY_BY_KEY.get(key)
    if not e or key in API_EXCLUDED:
        raise HTTPException(404, "Module inconnu ou non exposé")
    M = MODELS[key]
    rows = db.scalars(select(M).order_by(M.id).offset(offset).limit(limit)).all()
    total = db.scalar(select(func.count()).select_from(M))
    return {"total": total, "items": [{"id": r.id, **{f.name: _json(getattr(r, f.name)) for f in e.fields}} for r in rows]}


@router.get("/statistiques/demandes", summary="Nombre de demandes par formulaire et statut (sans données personnelles)")
def stats(_: ApiToken = Depends(token_auth), db: Session = Depends(get_db)):
    rows = db.execute(select(Submission.form_type, Submission.status, func.count()).group_by(Submission.form_type, Submission.status)).all()
    return [{"formulaire": f, "statut": s, "nombre": n} for f, s, n in rows]
