# État réel des fonctionnalités — cahier des charges V2.0 (42 sections)

État au 16 décembre 2026 (mises à jour : sections 25, 26, 30, 36, 38 et 39). Légende : **OT** opérationnelle et testée (test automatisé) · **DNT** développée, non testée · **ED** en développement · **AC** en attente de connexion (compte ou service à ouvrir par l'association) · **AJ** en attente de validation juridique · **IF** intégration future.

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
| Numéro d'adhérent attribué à la validation, carte avec QR (page de vérification sans donnée personnelle), historique des cotisations, prolongation de validité, attestation imprimable, alerte d'adhésions expirées | 25 | OT |
| Assemblées (AGO, AGE, CA) : convocations par e-mail aux seuls membres à jour (hors membres d'honneur), alerte si moins de 15 jours, feuille de présence, procurations (2 au maximum), votes à la majorité simple ou aux deux tiers selon les statuts, projet de PV imprimable, registre des membres | 25 | OT |
| Vote électronique à distance | 25 | IF (non prévu par les statuts : nécessiterait une modification) |
| Dossiers humanitaires : numéro unique, gestionnaire, public, critères de vulnérabilité, besoins, 8 étapes de la réception à l'archivage, historique horodaté (démarches, correspondances, décisions, changements d'étape), autorisation parentale obligatoire avant la mise en œuvre pour un enfant, budget individuel, financements, décision, clôture impossible sans évaluation des résultats ; cloisonnement par antenne | 26 | OT |
| Coordination médicale internationale | 27 | AJ (AIPD + hébergeur certifié HDS avant toute donnée médicale) |
| Multidevise (EUR, USD, ETB, DJF, SOS, SLSH, GBP, SAR, AED), taux et date de change conservés, conversion automatique en euros | 30 | OT |
| Double validation au-delà d'un seuil (1 000 € par défaut, réglable), par une autre personne habilitée ; alerte au tableau de bord | 30 | OT |
| Indicateur de rapprochement bancaire ; budgets par antenne (champ antenne) | 30 | DNT |
| Factures, trésorerie, bilan, export comptable pour l'expert-comptable | 30 | ED |
| Collecte d'invendus et économie circulaire | 31 | ED (stocks : OT) |
| Logistique internationale et douanes : palettes, conteneurs, devis, assurance | 32 | ED (expéditions de base : OT) |
| Ressources humaines | 33 | ED |
| Gouvernance des antennes et calendrier d'obligations par pays | 34 | ED |
| Registre des risques (criticité = probabilité × gravité), incidents et plaintes (traitement confidentiel), déclarations de conflits d'intérêts ; accès limité à la direction et à l'audit | 39 | OT |
| Signalement confidentiel en ligne | 39 | OT |
| Vérification des partenaires, procédure d'audit interne | 39 | ED |
| Page publique « Notre impact » : chiffres agrégés et anonymes, réalisé distinct de l'objectif, bénéficiaires non publiés en dessous de 5 | 38 | OT |
| Délais de traitement, satisfaction des bénéficiaires, rapports anonymisés | 38 | ED |

## Phase 4 — Automatisations, moteur de veille, intégrations, mobile

| Fonctionnalité | Section | État |
|---|---|---|
| Moteur de veille des financements (source, critères, montant, date limite, date de vérification, dédoublonnage) | 28 | ED (base des financeurs et des appels : OT) |
| Assistant de montage de projets et modèles | 29 | IF (sans abonnement IA obligatoire) |
| Google Drive, Gmail, Calendar, WhatsApp, SMS, HelloAsso, Stripe, réseaux sociaux, signature électronique | 35 | AC / IF |
| Application installable (PWA : manifeste, icônes, service worker) ; pages publiques consultables hors connexion ; administration et formulaires jamais mis en cache | 36 | OT (installation sur téléphone : à vérifier après mise en ligne en HTTPS) |
| Saisie hors connexion avec synchronisation | 36 | ED |
| Carte interactive (jamais de localisation de bénéficiaire) | 37 | ED |
| Automatisations configurables avec validation humaine | 40 | ED |

## Phase 5 — Tests, audit, déploiement, documentation

| Élément | État |
|---|---|
| 31 tests automatisés (tous réussis) | OT |
| Rapport de sécurité | Fourni (docs/SECURITE.md) |
| Déploiement privé (Render + Supabase, UE) | AC : comptes à créer par l'association |
| Nom de domaine | AC : disponibilité non vérifiable automatiquement, achat soumis à votre accord |
| Mise en ligne publique | Après validation de la version privée |

## Ajouts du 16 décembre 2026

| Fonction | État | Vérification |
|---|---|---|
| Visuels des actions en France (8) et à l'international (10) sur l'accueil | Fait | Capture ordinateur et mobile ; logos d'organismes tiers floutés |
| Logo officiel ADESEP INTERNATIONAL (en-tête, icônes, pied de page, aperçu de partage) | Fait | Capture |
| Logo AMIRA HOPE sur la page du programme (recadré sans la mention erronée « ADEPS ») | Fait | Capture mobile |
| Calendrier des obligations (statutaires, légales, financeurs, antennes) avec alertes à 30 jours et retards | Fait | Test automatisé |
| Ressources humaines (salariés, volontaires, services civiques, stagiaires) : module sensible, exclu de l'API, alerte de fin de contrat | Fait | Test automatisé |
| Carte interactive des implantations (page Antennes) : vue d'ensemble + zoom Corne de l'Afrique, détail au toucher ou au clavier, statut lu en base | Fait | Test automatisé + captures ordinateur et mobile |
| Sauvegarde hebdomadaire chiffrée via GitHub Actions, avec un accès base en lecture seule | Prête, à activer (3 secrets GitHub) | Accès lecture seule vérifié dans Supabase |
| Espaces personnels adhérents et bénévoles : ouverture sur invitation (lien unique, 7 jours), adhésion, carte avec QR, cotisations, tâches, événements, demande de rectification, changement de mot de passe, désactivation | Fait | Test automatisé (isolation entre personnes, lien à usage unique, verrouillage) + captures mobile |
| Contenu des 40 pages traduit en anglais, somali et arabe (statuts : français seul, version qui fait foi) ; menus et interface des nouveautés traduits ; avertissement « la version française fait foi » | Fait — somali et arabe à faire relire par des locuteurs natifs | Test automatisé + captures arabe (droite à gauche) et somali |
| Logistique et douanes : mode de transport, transit, colis, poids, valeur déclarée, caractère humanitaire, colisage, pro forma, attestation, MRN, coûts ; départ bloqué sans documents douaniers, distribution bloquée sans preuve de réception | Fait | Test automatisé |
| Migration automatique des nouvelles colonnes au démarrage (ajout seulement, jamais de suppression) | Fait | Test automatisé sur une ancienne table |
| Collectes d'invendus et économie circulaire : type, quantité, DLC ou DDM, statut jusqu'à redistribution, recyclage ou destruction ; redistribution alimentaire bloquée sans date ou avec DLC dépassée ; alerte à 2 jours | Fait | Test automatisé |
| Veille des financements : source, date de vérification sur la source officielle, alerte à revérifier après 30 jours, refus des doublons (même lien, ou même intitulé chez le même financeur) | Fait | Test automatisé |
| Vérification des partenaires : existence légale, comptes, listes de sanctions, niveau de risque ; convention impossible sans ces vérifications et sans référence | Fait | Test automatisé |
| Journal comptable annuel pour l'expert-comptable (CSV, débit/crédit en euros, devise et taux d'origine, justificatif, rapprochement) ; opérations non validées exclues et signalées | Fait | Test automatisé |
