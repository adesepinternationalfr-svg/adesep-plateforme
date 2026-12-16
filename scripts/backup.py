"""Sauvegarde JSON complète de la base (à planifier chaque semaine : GitHub Actions ou tâche Render).

python -m scripts.backup sauvegarde.json        → crée la sauvegarde
python -m scripts.backup --restore fichier.json → restaure (remplace toutes les données)
"""
import json
import sys

from app import backup
from app.db import SessionLocal
from app.seed import init_db

if __name__ == "__main__":
    restoring = len(sys.argv) == 3 and sys.argv[1] == "--restore"
    if restoring:
        init_db()  # la sauvegarde seule n'écrit rien : elle peut tourner avec un accès en lecture seule
    with SessionLocal() as db:
        if restoring:
            backup.restore(db, json.loads(open(sys.argv[2], encoding="utf-8").read()))
            print("Restauration terminée.")
        else:
            out = sys.argv[1] if len(sys.argv) > 1 else "sauvegarde.json"
            open(out, "wb").write(backup.dumps(db))
            print("Sauvegarde écrite :", out)
