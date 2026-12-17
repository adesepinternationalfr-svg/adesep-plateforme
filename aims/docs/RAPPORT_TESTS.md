# Rapport de tests — AIMS v0.1 pilote

Date : 17/12/2026. Environnement : Supabase `adesep-aims` (Paris) + build de production. Données : fictives uniquement.

## 1. Sécurité et circuits dans la base (31 tests, 31 réussis)

Méthode : comptes de test **sans mot de passe** (connexion impossible, domaine `example.invalid`), simulation de l'utilisateur
par `request.jwt.claims` et le rôle `authenticated` (fonction `_test_as`, réservée à l'administrateur de la base).

| # | Test | Attendu | Obtenu |
|---|---|---|---|
| T01 | Responsable LAS lit les bénéficiaires | 6 (LAS) | 6 ✅ |
| T02 | Enquêteur AWD lit les bénéficiaires de LAS | 0 | 0 ✅ |
| T03 | Partenaire externe lit les bénéficiaires | 0 | 0 ✅ |
| T04 | Partenaire externe lit le CRM | 0 | 0 ✅ |
| T05 | Compte sans rôle lit les implantations | 0 | 0 ✅ |
| T06 | Responsable LAS (non médical) lit les dossiers médicaux | 0 | 0 ✅ |
| T07 | Enquêteur AWD crée un bénéficiaire dans LAS | refusé | refusé (RLS) ✅ |
| T08 | Enquêteur AWD crée un bénéficiaire dans AWD | référence AWD | `AWD-2026-000001` ✅ |
| T09 | Enquêteur AWD lit les dépenses | 0 | 0 ✅ |
| T10 | Modification directe d'une quantité en stock | refusé | refusé ✅ |
| T11 | Sortie de 1 000 paquets pour un stock de 36 | refusé | « Stock insuffisant » ✅ |
| T12 | Dépense créée directement « validée » | refusé | refusé ✅ |
| T13 | Enquêteur lit le journal d'audit | 0 | 0 ✅ |
| T14 | Responsable d'antenne lit les rôles d'autrui | seulement les siens | 1 ✅ |
| T15 | Comptable LAS soumet une dépense de 50 USD | créée | `DEP-LAS-2026-000003` ✅ |
| T16 | Le comptable valide sa propre dépense | refusé | « Séparation des responsabilités » ✅ |
| T17 | Le responsable LAS valide cette dépense | validée | validée ✅ |
| T18 | Modification du montant après validation | refusé | « Montant verrouillé » ✅ |
| T19 | Comptable soumet 2 000 € | créée | `DEP-LAS-2026-000004` ✅ |
| T20 | Responsable LAS valide 2 000 € | refusé (direction) | refusé ✅ |
| T21 | Rejet sans motif | refusé | refusé ✅ |
| T22 | Rejet avec motif | rejetée | rejetée ✅ |
| T23 | Enquêteur AWD tente de payer une dépense LAS | aucune ligne | aucune ligne visible ✅ |
| T24 | Responsable LAS soumet un rapport mensuel (formulaire) | créé | `FORM-LAS-2026-000001` ✅ |
| T25 | Il valide son propre formulaire | refusé | refusé ✅ |
| T26 | Journal d'audit alimenté avec l'auteur | oui | oui (5 types d'opérations) ✅ |
| T27 | Visiteur anonyme lit les bénéficiaires | 0 | 0 ✅ |
| T28 | Visiteur anonyme lit les implantations | 0 | 0 ✅ |
| T29 | Statistiques publiques sans données fictives | 0 projet / bénéficiaires masqués | ✅ |
| T30 | Visiteur anonyme appelle `grant_role` | refusé | « permission denied » ✅ |
| T31 | Dossier médical réel (`is_demo = false`) | refusé par la base | refusé ✅ |

Les écritures de test sont marquées `[TEST]` et `is_demo` : elles seront supprimées avec la purge des données fictives.

## 2. Interface (108 vérifications, 108 réussies)

`web/e2e/smoke_ui.py` (Playwright + Chrome headless) ouvre **53 écrans** (tous les modules, formulaires, rapports, carte, administration)
en **format téléphone (390 × 844)** et **ordinateur (1366 × 900)**, plus l'ouverture du formulaire de création d'une dépense.
Critère : aucune erreur JavaScript, page rendue. Réseau Supabase simulé avec les données fictives réelles (fixtures).
Anomalie trouvée et corrigée : calendrier bloqué par une échéance sans date (corrigé, re-testé).

## 3. Tests unitaires (4/4)

Export CSV : échappement, neutralisation des formules Excel, BOM UTF-8, tableaux et valeurs vides.

## 4. Vérifié sur le site déployé

- Site public affiché sur téléphone (500 px), statistiques publiques vides car aucune donnée réelle ✅
- Accès direct à une page privée sans connexion → redirection vers la connexion ✅

## 5. Non testé à ce jour (honnêtement)

| Élément | Raison | Action |
|---|---|---|
| Connexion réelle avec mot de passe sur le site déployé | Je ne saisis pas de mot de passe | À faire par vous lors du premier accès |
| Réception des emails (confirmation, réinitialisation) | Fournisseur email Supabase par défaut, limité | Configurer un SMTP (voir sécurité) |
| Installation PWA sur un vrai téléphone Android | Pas d'appareil physique | À faire par vous : menu Chrome → « Installer l'application » |
| Sauvegarde / restauration | Non disponible en offre gratuite Supabase | Voir plan de sauvegarde |
| Double authentification de bout en bout | Nécessite un compte réel | À faire après votre premier accès |
| Génération PDF côté serveur | Non développée : PDF via l'impression du navigateur | — |
