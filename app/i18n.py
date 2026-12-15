"""Traductions : la clé est le texte français. Fichiers locales/*.json + surcharges en base (éditables)."""
import json
from pathlib import Path

from sqlalchemy import select

from . import config
from .db import SessionLocal
from .models import Translation

_DIR = Path(__file__).parent / "locales"
_FILES: dict[str, dict[str, str]] = {}
_OVERRIDES: dict[str, dict[str, str]] = {}


def load():
    for lang in config.LANGS:
        p = _DIR / f"{lang}.json"
        _FILES[lang] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    reload_overrides()


def reload_overrides():
    _OVERRIDES.clear()
    try:
        with SessionLocal() as db:
            for t in db.scalars(select(Translation)):
                _OVERRIDES.setdefault(t.lang, {})[t.key] = t.value
    except Exception:  # table absente au premier démarrage
        pass


def t(text: str, lang: str) -> str:
    if not text:
        return text
    return _OVERRIDES.get(lang, {}).get(text) or _FILES.get(lang, {}).get(text) or text


def all_keys() -> list[str]:
    keys = set()
    for d in _FILES.values():
        keys.update(d.keys())
    return sorted(keys)


def file_value(text: str, lang: str) -> str:
    return _FILES.get(lang, {}).get(text, "")
