"""Crée (ou réinitialise) le compte super-administrateur.

Usage : python -m scripts.create_admin email@exemple.org "Nom Prénom"
Un mot de passe provisoire aléatoire est affiché une seule fois ; il devra être changé
à la première connexion, puis la double authentification sera exigée.
Aucun mot de passe prédéfini n'existe dans le code.
"""
import secrets
import sys

from sqlalchemy import select

from app.db import SessionLocal
from app.models import User
from app.security import hash_password
from app.seed import init_db


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    email = sys.argv[1].strip().lower()
    name = sys.argv[2] if len(sys.argv) > 2 else ""
    init_db()
    temp = secrets.token_urlsafe(14) + "aA1!"
    with SessionLocal() as db:
        u = db.scalar(select(User).where(User.email == email)) or User(email=email)
        u.full_name, u.role, u.active = name or u.full_name or "", "super_admin", True
        u.password_hash, u.must_change_password = hash_password(temp), True
        u.totp_enabled, u.totp_secret, u.failed_logins, u.locked_until = False, "", 0, None
        db.add(u)
        db.commit()
    print(f"Super-administrateur : {email}\nMot de passe provisoire (à changer à la 1re connexion) : {temp}")


if __name__ == "__main__":
    main()
