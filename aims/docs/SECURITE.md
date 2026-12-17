# Rapport de sécurité et de protection des données — AIMS v0.1

## 1. Principes appliqués

- **Contrôle dans la base** : RLS activée sur les 52 tables ; aucune table n'est lisible sans politique explicite.
- **Moindre privilège** : un compte sans rôle ne voit rien ; chaque rôle est rattaché à une implantation (ou global).
- **Cloisonnement par antenne** : fonctions `can_read_branch`, `can_read_people`, `can_read_finance`, `can_read_confidential`, `can_access_medical`.
- **Séparation des responsabilités** (déclencheurs) : dépenses, demandes d'achat, budgets, formulaires — le demandeur ne valide jamais.
- **Seuil** : dépense ≥ 1 000 € (équivalent) validée uniquement par la direction internationale.
- **Traçabilité** : journal `audit_logs` (qui, quoi, quand) sur toutes les tables, sans copie du contenu.
- **Pas de suppression** : archivage (`archived_at`) ; suppression réservée au super administrateur ; anonymisation `anonymize_beneficiary()`.
- **Données médicales** : contrainte `is_demo = true` sur `medical_cases`, `medical_referrals`, `appointments` — la base refuse toute donnée réelle.
- **Cartographie** : coordonnées de ville uniquement ; aucun champ GPS pour les familles.
- **Hors connexion** : seule l'interface est mise en cache ; les données Supabase ne le sont jamais ; brouillons locaux uniquement pour les formulaires non confidentiels.
- **Exports** : neutralisation des formules Excel ; rapports sans nom de bénéficiaire ; statistiques publiques masquées sous 5.
- **Clés** : seule la clé publique (publishable) est dans l'application ; `service_role` n'est utilisée nulle part.

## 2. Matrice des droits (résumé)

| Rôle | Portée | Bénéficiaires | Finances | Stocks | Médical | Incidents | Rôles |
|---|---|---|---|---|---|---|---|
| Super administrateur | global | lecture/écriture | L/E | L/E | L/E (fictif) | L/E | attribue / retire |
| Direction internationale | global | L/E | L/E + validation > 1 000 € | L/E | — | L/E | lecture |
| Auditeur | global | lecture | lecture | lecture | — | lecture | lecture |
| Responsable d'antenne | antenne | L/E | L/E + validation | L/E | — | L/E | — |
| Responsable de département | antenne | L/E | lecture + demandes | lecture | — | signaler | — |
| Coordinateur de projet | antenne | L/E | lecture + demandes | lecture | — | signaler | — |
| Comptable | antenne | — | L/E + validation | lecture | — | signaler | — |
| Professionnel médical | antenne | lecture | — | lecture | L/E (fictif) | signaler | — |
| Responsable logistique | antenne | — | lecture + demandes | L/E | — | signaler | — |
| Enquêteur | antenne | L/E | — | lecture | — | signaler | — |
| Bénévole | antenne | — | — | lecture | — | signaler | — |
| Partenaire externe | — | — | — | — | — | — | — |

Détail exact : `supabase/migrations/0002_security.sql`.

## 3. Analyse Supabase (advisors) après durcissement

- Corrigé : fonctions internes non exécutables par les utilisateurs ; `search_path` fixé.
- Accepté : `public_stats()` appelable sans connexion (statistiques publiques agrégées, sans donnée fictive ni effectif < 5).
- Accepté : fonctions d'habilitation exécutables par les utilisateurs connectés (nécessaire aux politiques RLS ; elles ne révèlent que les droits de l'appelant).
- Information : `ref_counters` sans politique = inaccessible, voulu.

## 4. Actions restantes (à faire dans le tableau de bord Supabase — votre intervention)

1. **Authentication → URL Configuration** : Site URL = `https://adesep-aims.onrender.com` et ajouter `https://adesep-aims.onrender.com/**` aux Redirect URLs (sinon les liens des emails pointent vers localhost).
2. **Authentication → Providers → Email** : activer « Leaked password protection » (signalé par l'analyse).
3. **SMTP** : le fournisseur d'emails par défaut n'envoie qu'aux membres de l'organisation Supabase et avec un faible débit ; configurer un SMTP (ex. Brevo, offre gratuite) avant d'inviter d'autres utilisateurs.
4. **Double authentification** : l'activer pour tous les comptes super administrateur, direction, comptable et médical (l'exiger dans la base est prévu en v0.2).
5. **Sauvegardes** : l'offre gratuite n'en fait pas ; voir `docs/BUDGET_RISQUES_MAINTENANCE.md`.

## 5. Conformité — ce qui reste à valider avant des données réelles

- **RGPD** : registre des traitements, mentions d'information (présentes sur le formulaire LAS), base légale par traitement, AIPD pour les données d'enfants vulnérables.
- **Transferts internationaux** : données collectées hors UE et stockées à Paris — documenter dans le registre.
- **Données de santé** : hébergeur certifié HDS obligatoire (art. L.1111-8 du code de la santé publique) avant toute donnée médicale réelle ; Supabase et Render ne sont pas certifiés HDS.
- **Protection de l'enfance / PSEA** : politique et code de conduite à adopter par le Bureau ; le formulaire PROT-01 et le module Incidents sont prêts.
- **Comptabilité** : le module financier est un outil de suivi, pas une comptabilité légale ; export vers l'expert-comptable à définir.
