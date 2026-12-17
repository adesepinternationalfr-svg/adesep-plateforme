# AIMS — ADESEP International Management System

Version pilote **0.1** — 17/12/2026 — **données exclusivement fictives**.

- Application : https://adesep-aims.onrender.com (site public) · https://adesep-aims.onrender.com/#/login (espace privé)
- Base de données : Supabase, projet `adesep-aims` (réf. `kwqqavvlmqrzanwgeqtp`), région Paris (eu-west-3), offre gratuite
- Hébergement de l'interface : Render, site statique `adesep-aims` (offre gratuite, déploiement automatique à chaque commit sur la branche `aims`)
- Code : dépôt privé `adesepinternationalfr-svg/adesep-plateforme`, branche `aims`, dossier `aims/`

## Architecture

```
Téléphone / ordinateur (PWA installable)
        │  HTTPS
        ▼
Render (site statique, CDN)  ── React 18 + TypeScript + Vite + Tailwind + Leaflet/OpenStreetMap
        │  clé publique (publishable) uniquement
        ▼
Supabase (Paris) ── PostgreSQL 17 + Auth (mot de passe + TOTP) + Row Level Security
        • 52 tables · 7 migrations versionnées · déclencheurs de circuit · journal d'audit
```

Toutes les autorisations sont contrôlées **dans la base** (politiques RLS et déclencheurs), pas seulement dans l'interface.
La clé `service_role` n'est utilisée nulle part dans le code ni dans le navigateur.

**Écart avec le cahier des charges :** Cloudflare Pages était demandé ; aucun accès Cloudflare n'était disponible.
Render (déjà utilisé par l'association) héberge l'interface statique gratuitement. Migration vers Cloudflare Pages possible à tout moment :
même commande de build (`npm ci && npm run build`), dossier publié `dist`, mêmes deux variables d'environnement.

## Arborescence

```
aims/
  supabase/migrations/  0001_schema · 0002_security · 0003_reference_data · 0004_form_templates
                        0005_demo_data · 0006_purge_demo_function (non appliquée) · 0007_hardening
  supabase/forms/       build_forms.py (génère 0004 à partir des définitions de formulaires)
  supabase/tests/       rls_tests.sql (comptes de test sans mot de passe + fonction _test_as)
  web/                  application React (src/lib/modules.ts = moteur de modules)
  web/e2e/              smoke_ui.py (Playwright, 108 écrans) · fixtures.json · screens/
  docs/                 dictionnaire, sécurité, tests, manuels, budget, risques, maintenance, suivi
```

## Installation locale

```bash
cd aims/web
cp .env.example .env        # URL + clé publique Supabase
npm ci
npm run dev                 # http://localhost:5173
npm test                    # tests unitaires (vitest)
npm run build               # dist/ (PWA incluse)
```

## Base de données

Appliquer les migrations dans l'ordre (éditeur SQL Supabase ou `supabase db push`) : 0001 → 0005, puis 0007.
`0006_purge_demo_function.sql` crée `purge_demo_data()` qui supprime toutes les données fictives : à appliquer et exécuter
**juste avant** la mise en service réelle (la confirmation vous a été demandée par Supabase).

Ajouter un formulaire : compléter `supabase/forms/build_forms.py` (ou insérer directement dans `form_templates`
avec un schéma JSON `sections[].fields[]`). Aucune modification du code de l'application n'est nécessaire.

Ajouter un écran de gestion : une entrée dans `web/src/lib/modules.ts` (table, champs, actions de circuit).

## Premier accès administrateur

1. Ouvrir https://adesep-aims.onrender.com/#/login → « Créer un compte » avec l'adresse de l'association.
2. Confirmer l'adresse via l'email reçu (si le lien ouvre une page introuvable, le compte est quand même confirmé).
3. Demander l'attribution du rôle `super_admin` (une seule commande SQL, voir `docs/MANUEL_ADMIN.md`).
4. Activer la double authentification dans « Mon compte ».

Voir aussi : `docs/SECURITE.md`, `docs/RAPPORT_TESTS.md`, `docs/SUIVI.md`.
