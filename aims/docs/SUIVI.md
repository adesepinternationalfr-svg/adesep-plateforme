# Tableau de suivi — AIMS (au 17/12/2026)

États : Étudié · Conçu · Programmé · Testé · **Déployé** · Opérationnel (= validé pour un usage réel : aucun à ce jour) · En attente · Non disponible.
Pourcentage = part des fonctionnalités demandées pour le module qui sont programmées **et** testées.

| Phase | Module | État réel | % | Tests | Blocage / prochaine action |
|---|---|---|---|---|---|
| 1 | Audit et reprise | Terminé | 100 | — | Prototypes AIMS.html / AIMS_V02.html, ADESEP_Formulaires_A4.zip et 25 formulaires × 6 non retrouvés dans le Drive : merci d'indiquer leur emplacement |
| 2 | Schéma, migrations, dictionnaire | Déployé | 100 | 52 tables créées | — |
| 3 | Infrastructure (Supabase Paris, GitHub, Render) | Déployé | 90 | site en ligne | Cloudflare Pages non accessible → Render ; URL de redirection et SMTP à régler dans Supabase |
| 4 | Authentification, 12 rôles, RLS, MFA | Déployé | 85 | 31/31 base | MFA facultative (obligation en v0.2) ; premier super admin à créer |
| 5 | 7 portails et navigation | Déployé | 60 | 108/108 écrans | Public, direction, antennes, santé (fictif), partenaires : faits. Donateurs : registre interne seulement (pas de paiement). Enquêteurs : formulaires mobiles ; collecte hors connexion via Kobo à paramétrer |
| 6 | Implantations, départements, personnel, documents | Déployé | 75 | oui | Responsables « À CONFIRMER » ; synchronisation Google Drive : non disponible (liens Drive manuels) |
| 7 | Projets, tâches (liste, Kanban, chronologie), jalons | Déployé | 80 | oui | Vue calendrier mensuelle graphique à venir (liste d'échéances faite) |
| 8 | Humanitaire (familles, bénéficiaires, consentements, distributions, MEH-LAS) | Déployé | 70 | oui | AMIRA HOPE et MAILA : programmes séparés créés ; espaces dédiés détaillés en v0.2 ; médical bloqué (HDS) |
| 9 | Finances (budgets, dépenses, caisse, dons, subventions, multidevise) | Déployé | 65 | circuits testés | Rapprochement bancaire, factures, export comptable : à venir ; pas une comptabilité légale |
| 10 | CRM partenaires, candidatures, conventions, échéances | Déployé | 75 | oui | Correspondances/emails : non disponible |
| 11 | Achats, stocks, lots, péremption, distributions | Déployé | 70 | stocks négatifs refusés | Transport, conteneurs, douanes : à venir |
| 12 | Bibliothèque de formulaires (moteur configurable, A4/PDF, circuit) | Déployé | 40 | circuit testé | 9 modèles sur 220 ; somali pour 2 modèles ; PDF via impression du navigateur |
| 13 | Intégrations (Excel/CSV, Power BI, Kobo, Drive) | Partiel | 30 | CSV/Excel testés | Power BI, Kobo, Drive : à venir |
| 14 | Mobile / PWA / hors connexion | Déployé | 60 | écrans téléphone testés | Installation sur un vrai Android à vérifier par vous ; brouillons hors connexion limités aux formulaires non confidentiels |
| 15 | Tests | Fait | — | 31 base + 108 interface + 4 unitaires | E2E avec connexion réelle à faire après création du premier compte |
| 16 | Déploiement pilote | Déployé | 100 | URL vérifiée | https://adesep-aims.onrender.com |
| 17 | Manuels, maintenance, sauvegarde | Fait (v1) | 70 | — | Formation des responsables à organiser |

**Coûts engagés : 0 €.** Aucun abonnement, paiement ou publication officielle n'a été effectué.

## Fonctionnalités restantes (priorisées)

1. Espaces dédiés AMIRA HOPE et MAILA (démarches, correspondances, relances) — sans données médicales réelles
2. Formulaire LAS-MEH-01 dans KoboToolbox + import CSV vers AIMS
3. MFA obligatoire pour les rôles sensibles ; second super administrateur
4. Intégration des formulaires existants restants (après localisation des fichiers) → objectif 220 × 3 langues
5. Rapprochement bancaire, factures, export comptable
6. Vue calendrier mensuelle, organigramme interactif détaillé, carte des projets
7. Vues anonymisées pour Power BI / Metabase
8. Export `pg_dump` chiffré hebdomadaire
