"""Création des tables et contenu initial (idempotent : ne remplace jamais un contenu modifié)."""
import json
from pathlib import Path

from sqlalchemy import inspect, select, text

from . import content, entities  # noqa: F401  (enregistre les tables des modules)
from .db import Base, SessionLocal, engine
from .models import Page


def add_missing_columns():
    """Migration légère : ajoute les colonnes nouvelles d'une table existante (toujours facultatives).
    Ne supprime ni ne modifie jamais une colonne existante."""
    insp = inspect(engine)
    with engine.begin() as conn:
        for table in Base.metadata.sorted_tables:
            if not insp.has_table(table.name):
                continue
            have = {c["name"] for c in insp.get_columns(table.name)}
            for col in table.columns:
                if col.name not in have:
                    ddl = col.type.compile(dialect=engine.dialect)
                    conn.execute(text(f'ALTER TABLE {table.name} ADD COLUMN "{col.name}" {ddl}'))


def init_db():
    Base.metadata.create_all(engine)
    add_missing_columns()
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
