# État réel des fonctionnalités — cahier des charges V2.0 (42 sections)

État au 15 décembre 2026. Légende : **OT** opérationnelle et testée (test automatisé) · **DNT** développée, non testée · **ED** en développement · **AC** en attente de connexion (compte ou service à ouvrir par l'association) · **AJ** en attente de validation juridique · **IF** intégration future.

## Phase 1 — Site institutionnel, identité, multilingue, formulaires

| Fonctionnalité | Section | État |
|---|---|---|
| 35 pages publiques (dont pages légales, protection de l'enfance, cookies) | 5 | OT |
| Contenus fidèles aux statuts du 11/07/2026 ; mentions « À CONFIRMER » | 2, 23 | OT |
| 4 programmes (AMIRA HOPE, MAILA, Centre de Borama, Mère-Enfant-Handicap), sans données individuelles | 6 | OT |
| Antennes : opérationnelle / en préparation / projet ; jamais « enregistrée » sans justificatif | 7 | OT |
| 17 formulaires, enregistrement en base, référence unique ADS-XXX-AAAA-NNNNN | 8 | OT |
| Validation serveur, anti-spam (piège, délai, limite horaire), CSRF | 8, 16 | OT |
| Accusé de réception multilingue et alerte interne (boîte d'envoi) | 8, 15 | OT (envoi réel : AC, SMTP) |
| Dons en ligne | 8 | AJ / AC (HelloAsso ou Stripe après validation bancaire) ; promesse de don OT |
| Français, anglais, somali, arabe (RTL), traductions modifiables dans l'admin | 13 | OT (somali/arabe : relecture native requise) |
| Contenu des pages en EN/SO/AR | 13 | ED (affichage en français avec avertissement) |
| Moteur de recherche interne | 5 | OT |
| SEO : sitemap, hreflang, données structurées NGO, robots | 19 | OT |
| Identité visuelle, logo original, accessibilité (contrastes, focus, lecteurs d'écran), mobile | 14 | OT (contrôle visuel + test) ; audit RGAA complet : ED |
| Statistiques de fréquentation sans cookie | 19 | IF |

## Phase 2 — Administration, base, adhérents, bénévoles, partenaires, projets

| Fonctionnalité | Section | État |
|---|---|---|
| 18 modules de gestion (membres, bénévoles, bénéficiaires, partenaires, donateurs, projets, tâches, antennes, subventions, financeurs, campagnes, stocks/matériel médical, logistique, documents, finances, indicateurs, communications, événements) | 9 | OT |
| 12 rôles, moindre privilège, isolation par antenne | 9 | OT |
| Authentification, mots de passe hachés (bcrypt), 2FA obligatoire pour les rôles sensibles, verrouillage après 5 échecs | 16 | OT |
| Journal des opérations, en-têtes de sécurité (CSP, HSTS), anti-XSS, anti-injection SQL | 16 | OT |
| Export CSV et Excel, import CSV, rapports par pays / antenne / financeur | 12 | OT |
| API REST documentée (/api/docs), jetons, exclusion des données personnelles | 12 | OT |
| Sauvegarde / restauration JSON ; purge selon les durées de conservation | 16 | OT |
| Sauvegarde automatique hebdomadaire chiffrée (GitHub Actions) | 16, 41 | DNT (AC : dépôt GitHub) |
| Conversion d'une demande en fiche (adhésion → membre, etc.) | 25 | OT |
| Alertes : échéances de subventions, tâches en retard | 10, 40 | OT |

## Phase 3 — Humanitaire, antennes, comptabilité, logistique, subventions (à développer)

| Fonctionnalité | Section | État |
|---|---|---|
| Espaces personnels (adhérents, bénévoles, donateurs, partenaires, salariés…) | 24 | ED |
| Numéro d'adhérent, carte QR sans donnée sensible, cotisations, renouvellement, convocations, votes, attestations, registre | 25 | ED |
| Dossiers humanitaires avec circuit complet (réception → clôture) | 26 | ED (fiche bénéficiaire sans donnée médicale : OT) |
| Coordination médicale internationale | 27 | AJ (AIPD + hébergeur certifié HDS avant toute donnée médicale) |
| Comptabilité multidevise (EUR, USD, ETB, DJF), taux et date de change, double validation, rapprochement bancaire | 30 | ED (opérations simples en EUR : OT) |
| Collecte d'invendus et économie circulaire | 31 | ED (stocks : OT) |
| Logistique internationale et douanes : palettes, conteneurs, devis, assurance | 32 | ED (expéditions de base : OT) |
| Ressources humaines | 33 | ED |
| Gouvernance des antennes et calendrier d'obligations par pays | 34 | ED |
| Protection, éthique, registre des risques, incidents | 39 | ED (signalement confidentiel : OT) |
| Tableaux d'impact publics (réalisé ou prévisionnel) | 38 | ED |

## Phase 4 — Automatisations, moteur de veille, intégrations, mobile

| Fonctionnalité | Section | État |
|---|---|---|
| Moteur de veille des financements (source, critères, montant, date limite, date de vérification, dédoublonnage) | 28 | ED (base des financeurs et des appels : OT) |
| Assistant de montage de projets et modèles | 29 | IF (sans abonnement IA obligatoire) |
| Google Drive, Gmail, Calendar, WhatsApp, SMS, HelloAsso, Stripe, réseaux sociaux, signature électronique | 35 | AC / IF |
| Application installable (PWA) et saisie hors connexion | 36 | ED |
| Carte interactive (jamais de localisation de bénéficiaire) | 37 | ED |
| Automatisations configurables avec validation humaine | 40 | ED |

## Phase 5 — Tests, audit, déploiement, documentation

| Élément | État |
|---|---|
| 24 tests automatisés (tous réussis) | OT |
| Rapport de sécurité | Fourni (docs/SECURITE.md) |
| Déploiement privé (Render + Supabase, UE) | AC : comptes à créer par l'association |
| Nom de domaine | AC : disponibilité non vérifiable automatiquement, achat soumis à votre accord |
| Mise en ligne publique | Après validation de la version privée |
