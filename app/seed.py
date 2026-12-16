"""Création des tables et contenu initial (idempotent : ne remplace jamais un contenu modifié)."""
import json
from pathlib import Path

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
        # Traductions des pages (anglais, somali, arabe). Les statuts ne sont pas traduits : seule la version française fait foi.
        status_fr = {slug: v[4] for slug, v in content.PAGES.items()}
        have = {(p.slug, p.lang) for p in db.scalars(select(Page).where(Page.lang != "fr"))}
        for lang in ("en", "so", "ar"):
            path = Path(__file__).parent / "content" / f"pages_{lang}.json"
            if not path.exists():
                continue
            for slug, v in json.loads(path.read_text(encoding="utf-8")).items():
                if slug in status_fr and slug != "statuts" and (slug, lang) not in have:
                    db.add(Page(slug=slug, lang=lang, title=v["title"], summary=v["summary"], body=v["body"],
                                section=content.PAGES[slug][1], status=status_fr[slug]))
        Ant = entities.MODELS["antennes"]
        if not db.scalar(select(Ant.id).limit(1)):
            for nom, pays, ville, statut in content.DEFAULT_ANTENNAS:
                db.add(Ant(nom=nom, pays=pays, ville=ville, statut=statut, enregistrement_legal=False, created_by="initialisation"))
        db.commit()
