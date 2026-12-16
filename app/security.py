"""Mots de passe, 2FA, rôles, CSRF, limitation de débit, journal."""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from .models import now as _now

import bcrypt
import pyotp
from fastapi import HTTPException, Request
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from . import config
from .models import AuditLog, RateHit, User, now

# ---------------------------------------------------------------- mots de passe

def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode()[:72], bcrypt.gensalt(rounds=12)).decode()


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode()[:72], hashed.encode())
    except ValueError:
        return False


def password_problem(pw: str) -> str:
    if len(pw) < 12:
        return "Le mot de passe doit faire au moins 12 caractères."
    kinds = sum([any(c.islower() for c in pw), any(c.isupper() for c in pw), any(c.isdigit() for c in pw), any(not c.isalnum() for c in pw)])
    if kinds < 3:
        return "Mélangez au moins 3 types : minuscules, majuscules, chiffres, symboles."
    return ""


# ---------------------------------------------------------------- 2FA (TOTP)

def new_totp_secret() -> str:
    return pyotp.random_base32()


def totp_uri(user: User) -> str:
    return pyotp.TOTP(user.totp_secret).provisioning_uri(name=user.email, issuer_name="ADESEP INTERNATIONAL")


def verify_totp(secret: str, code: str) -> bool:
    return bool(secret) and pyotp.TOTP(secret).verify(code.strip().replace(" ", ""), valid_window=1)


# ---------------------------------------------------------------- rôles
# Moindre privilège : chaque rôle reçoit une liste explicite de modules et d'actions.
# Actions : view, edit, delete, export. "*" = tous les modules.

ROLES = {
    "super_admin": "Super-administrateur", "president": "Président", "directeur": "Directeur exécutif",
    "secretaire": "Secrétaire général(e)", "tresorier": "Trésorier", "coordinateur": "Coordinateur international",
    "resp_antenne": "Responsable d'antenne", "resp_projet": "Responsable de projet",
    "gestionnaire": "Gestionnaire de dossiers", "benevole": "Bénévole", "partenaire": "Partenaire", "auditeur": "Auditeur",
}
ALL = {"view", "edit", "delete", "export"}
RW = {"view", "edit", "export"}
R = {"view"}
RE = {"view", "export"}

PERMS: dict[str, dict[str, set]] = {
    "super_admin": {"*": ALL, "users": ALL, "settings": ALL, "submissions": ALL, "confidential": ALL, "pages": ALL, "audit": RE, "backup": ALL},
    "president": {"*": ALL, "users": RW, "submissions": ALL, "confidential": RW, "pages": RW, "audit": RE, "backup": RE},
    "directeur": {"*": RW, "submissions": RW, "confidential": RW, "pages": RW, "audit": R},
    "secretaire": {"obligations": ALL, "assemblees": ALL, "cotisations": RW, "membres": ALL, "benevoles": RW, "documents": ALL, "communications": RW, "evenements": RW, "taches": RW,
                   "partenaires": R, "projets": R, "submissions": RW, "pages": RW},
    "tresorier": {"collectes": R, "obligations": RW, "cotisations": ALL, "finances": ALL, "donateurs": RW, "subventions": RW, "campagnes": RW, "projets": R, "stocks": RE,
                  "membres": R, "indicateurs": RE, "documents": R},
    "coordinateur": {"collectes": RW, "obligations": RW, "antennes": RW, "projets": RW, "taches": RW, "partenaires": RW, "financeurs": RW, "subventions": RW,
                     "expeditions": RW, "stocks": RW, "indicateurs": RW, "beneficiaires": RW, "dossiers": RW, "benevoles": RW,
                     "evenements": RW, "submissions": R},
    "resp_antenne": {"collectes": RW, "obligations": RW, "dossiers": RW, "projets": RW, "taches": RW, "benevoles": RW, "beneficiaires": RW, "indicateurs": RW, "antennes": R},
    "resp_projet": {"projets": RW, "taches": RW, "indicateurs": RW, "subventions": R, "stocks": R, "expeditions": R},
    "gestionnaire": {"dossiers": RW, "submissions": RW, "beneficiaires": RW, "taches": RW, "membres": R, "benevoles": R},
    "benevole": {"taches": R, "evenements": R, "assemblees": set()},
    "partenaire": {"projets": R, "indicateurs": R},
    "auditeur": {"*": RE, "audit": RE},
}
# Modules exclus du joker "*" : ils doivent être accordés nommément
SENSITIVE_MODULES = {"beneficiaires", "donateurs", "finances", "dossiers", "risques", "incidents", "conflits", "personnel"}
EXPLICIT_ONLY = {"users", "settings", "confidential", "audit", "backup"} | SENSITIVE_MODULES
FIN_VALIDATORS = {"super_admin", "president", "tresorier", "directeur"}
ADMIN_ROLES_REQUIRING_2FA = {"super_admin", "president", "directeur", "secretaire", "tresorier", "coordinateur", "auditeur"}


def can(user: User | None, module: str, action: str = "view") -> bool:
    if not user or not user.active:
        return False
    perms = PERMS.get(user.role, {})
    if module in perms:
        return action in perms[module]
    if module not in EXPLICIT_ONLY and "*" in perms:
        return action in perms["*"]
    # Les rôles larges gardent l'accès aux données sensibles qui leur reviennent
    if module in SENSITIVE_MODULES and user.role in {"super_admin", "president", "directeur", "auditeur"}:
        return action in (ALL if user.role in {"super_admin", "president"} else (RW if user.role == "directeur" else RE))
    return False


def require(user: User | None, module: str, action: str = "view"):
    if not can(user, module, action):
        raise HTTPException(status_code=403, detail="Accès refusé")


# ---------------------------------------------------------------- CSRF

def csrf_token(request: Request) -> str:
    tok = request.session.get("csrf")
    if not tok:
        tok = secrets.token_urlsafe(32)
        request.session["csrf"] = tok
    return tok


def check_csrf(request: Request, token: str | None):
    expected = request.session.get("csrf")
    if not expected or not token or not hmac.compare_digest(expected, token):
        raise HTTPException(status_code=400, detail="Jeton de sécurité invalide. Rechargez la page.")


# ---------------------------------------------------------------- limitation de débit

def client_key(request: Request) -> str:
    ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (request.client.host if request.client else "?")
    return hashlib.sha256((config.SECRET_KEY + ip).encode()).hexdigest()[:32]  # IP jamais stockée en clair


def rate_limited(db: Session, bucket: str, key: str, limit: int, minutes: int) -> bool:
    since = now() - timedelta(minutes=minutes)
    db.execute(delete(RateHit).where(RateHit.at < now() - timedelta(days=1)))
    n = db.scalar(select(func.count()).select_from(RateHit).where(RateHit.bucket == bucket, RateHit.key == key, RateHit.at >= since))
    if n >= limit:
        return True
    db.add(RateHit(bucket=bucket, key=key))
    db.commit()
    return False


# ---------------------------------------------------------------- journal

def audit(db: Session, user_email: str, action: str, target: str = "", detail: str = "", request: Request | None = None):
    db.add(AuditLog(user_email=user_email, action=action, target=target, detail=detail[:2000],
                    ip=client_key(request)[:16] if request else ""))
    db.commit()


def hash_token(tok: str) -> str:
    return hashlib.sha256(tok.encode()).hexdigest()


def is_locked(user: User) -> bool:
    return bool(user.locked_until and user.locked_until > _now())
