# ADESEP INTERNATIONAL — plateforme institutionnelle et de gestion

Site public multilingue (FR, EN, SO, AR) et logiciel de gestion associative pour ADESEP INTERNATIONAL, association loi 1901 (Rennes).

- **Technologies ouvertes** : Python 3.13, FastAPI, SQLAlchemy, Jinja2. Base SQLite en local, PostgreSQL en production. Aucune dépendance payante ni JavaScript tiers.
- **Transférable** : fonctionne sur n'importe quel hébergeur Python (Render, OVHcloud, Infomaniak, serveur associatif…) avec n'importe quel PostgreSQL.
- **Données exportables** : CSV, Excel, sauvegarde JSON complète, API REST.

## Démarrer en local (5 minutes)

```bash
python -m venv .venv && source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                                     # puis renseigner SECRET_KEY
python -m scripts.create_admin votre@email.org "Prénom Nom"   # affiche un mot de passe provisoire
uvicorn app.main:app --reload
```

- Site : http://localhost:8000/fr/
- Administration : http://localhost:8000/admin/ (changement du mot de passe, puis activation de la double authentification au premier accès)
- API : http://localhost:8000/api/docs

## Tests

```bash
pytest -q        # 24 tests de bout en bout, données fictives uniquement
```

## Structure

```
app/
  main.py         démarrage, en-têtes de sécurité, version de test privée
  public.py       site public, formulaires, recherche, sitemap
  admin.py        espace de gestion (modules, demandes, rapports, utilisateurs, sauvegardes)
  api.py          API REST v1 (lecture seule, jetons)
  entities.py     définition des 18 modules de gestion (tables, écrans, exports générés)
  forms_def.py    définition et validation des 17 formulaires
  security.py     rôles et permissions, 2FA, CSRF, limitation de débit, journal
  content.py      contenu initial des pages (modifiable dans l'admin)
  content/statuts.md   statuts du 11 juillet 2026
  locales/        traductions (EN, SO, AR)
scripts/          create_admin, backup (sauvegarde / restauration), build_locales
docs/             guides, rapports, analyse des statuts, état des fonctionnalités, budget
```

## Documentation

- [Guide de déploiement](docs/DEPLOIEMENT.md)
- [Guide administrateur](docs/GUIDE_ADMIN.md)
- [Rapport de sécurité](docs/SECURITE.md)
- [Rapport des tests](docs/RAPPORT_TESTS.md)
- [Analyse des statuts](docs/ANALYSE_STATUTS.md)
- [État réel des fonctionnalités (42 sections)](docs/ETAT_FONCTIONNALITES.md)
- [Budget et services](docs/BUDGET.md)
