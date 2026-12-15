# Guide de déploiement — Render (application) + Supabase (base de données), 0 € au départ

Ces trois comptes sont créés au nom de l'association. Aucun achat n'est nécessaire.

## 1. GitHub (code source et sauvegardes)
1. Créer un compte sur github.com, puis un dépôt **privé** `adesep-international`.
2. Y envoyer ce code (`git remote add origin …` puis `git push -u origin main`).

## 2. Supabase (base PostgreSQL, Union européenne)
1. supabase.com → New project → nom `adesep`, région **Frankfurt (eu-central-1)**, mot de passe de base fort (à conserver dans un gestionnaire de mots de passe).
2. Project Settings → Database → Connection string → **Session pooler** → copier l'URI.

Limites de l'offre gratuite : 500 Mo de base par projet, **aucune sauvegarde automatique**, mise en pause après une semaine sans activité. Le workflow `sauvegarde.yml` interroge le site chaque jour et fait une sauvegarde chiffrée chaque dimanche.

## 3. Render (application web, région Francfort)
1. render.com → New → **Blueprint** → choisir le dépôt GitHub (le fichier `render.yaml` est lu automatiquement).
2. Renseigner les variables demandées :
   - `DATABASE_URL` : l'URI Supabase ;
   - `SITE_URL` : l'adresse donnée par Render (ex. `https://adesep-international.onrender.com`) ;
   - `PREVIEW_PASSWORD` : un mot de passe partagé pour la **version de test privée** (tout le site est protégé).
3. Une fois le service en ligne, dans l'onglet Shell de Render :
   `python -m scripts.create_admin direction@… "Prénom Nom"` → note le mot de passe provisoire.

Offre gratuite Render : mise en veille après 15 minutes sans visite ; le premier affichage suivant prend environ une minute.

## 4. Sauvegardes chiffrées (GitHub Actions)
Dans le dépôt → Settings → Secrets and variables → Actions, créer : `DATABASE_URL`, `SITE_URL`, `BACKUP_PASSPHRASE` (longue phrase secrète, conservée hors ligne). Les sauvegardes `.gpg` sont gardées 90 jours dans l'onglet Actions.

Déchiffrer : `gpg -d sauvegarde.json.gpg > sauvegarde.json`. Restaurer : `python -m scripts.backup --restore sauvegarde.json`, ou depuis Administration → Sauvegarde.

## 5. Mise en ligne publique (après validation)
- Vider `PREVIEW_PASSWORD` dans Render.
- Nom de domaine (achat soumis à l'accord de l'association) : Render → Settings → Custom Domains, puis enregistrements DNS chez le bureau d'enregistrement. HTTPS est automatique.
- Messagerie : renseigner `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`, `MAIL_FROM`, `NOTIFY_TO` ; les e-mails en attente partent depuis Administration → E-mails.
- Google Search Console : déclarer `https://…/sitemap.xml`.

## Changer d'hébergeur
Toute machine avec Python 3.11 ou plus et PostgreSQL convient : `pip install -r requirements.txt` puis `uvicorn app.main:app`. Les données se transfèrent avec la sauvegarde JSON.
