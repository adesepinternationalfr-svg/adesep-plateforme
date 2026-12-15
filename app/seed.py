"""Création des tables et contenu initial (idempotent : ne remplace jamais un contenu modifié)."""
from sqlalchemy import select

from . import content, entities  # noqa: F401  (enregistre les tables des modules)
from .db import Base, SessionLocal, engine
from .models import Page


def init_db():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        existing = {p.slug for p in db.scalars(select(Page).where(Page.lang == "fr"))}
        for slug, (title, section, summary, body, status) in content.PAGES.items():
            if slug not in existing:
                db.add(Page(slug=slug, lang="fr", title=title, section=section, summary=summary, body=body, status=status))
        Ant = entities.MODELS["antennes"]
        if not db.scalar(select(Ant.id).limit(1)):
            for nom, pays, ville, statut in content.DEFAULT_ANTENNAS:
                db.add(Ant(nom=nom, pays=pays, ville=ville, statut=statut, enregistrement_legal=False, created_by="initialisation"))
        db.commit()
