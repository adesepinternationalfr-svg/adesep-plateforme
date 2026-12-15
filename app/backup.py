"""Sauvegarde et restauration complètes au format JSON (indépendant du moteur de base)."""
import datetime as dt
import decimal
import json

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .db import Base

FORMAT = "adesep-backup-v1"


def _ser(v):
    if isinstance(v, (dt.datetime, dt.date)):
        return {"__dt__": v.isoformat(), "d": isinstance(v, dt.datetime)}
    if isinstance(v, decimal.Decimal):
        return float(v)
    return v


def _de(v):
    if isinstance(v, dict) and "__dt__" in v:
        return dt.datetime.fromisoformat(v["__dt__"]) if v["d"] else dt.date.fromisoformat(v["__dt__"])
    return v


def dump(db: Session) -> dict:
    out = {"format": FORMAT, "created": dt.datetime.now(dt.timezone.utc).isoformat(), "tables": {}}
    for table in Base.metadata.sorted_tables:
        if table.name == "rate_hits":
            continue
        rows = db.execute(select(table)).mappings().all()
        out["tables"][table.name] = [{k: _ser(v) for k, v in r.items()} for r in rows]
    return out


def dumps(db: Session) -> bytes:
    return json.dumps(dump(db), ensure_ascii=False).encode()


def restore(db: Session, data: dict):
    if data.get("format") != FORMAT:
        raise ValueError("Fichier de sauvegarde non reconnu.")
    tables = {t.name: t for t in Base.metadata.sorted_tables}
    for table in reversed(Base.metadata.sorted_tables):
        if table.name in data["tables"]:
            db.execute(delete(table))
    for name, rows in data["tables"].items():
        if name in tables and rows:
            cols = set(tables[name].c.keys())
            db.execute(tables[name].insert(), [{k: _de(v) for k, v in r.items() if k in cols} for r in rows])
    db.commit()
