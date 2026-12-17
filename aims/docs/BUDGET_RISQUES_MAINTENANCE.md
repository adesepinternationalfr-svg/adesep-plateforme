# Budget de fonctionnement, registre des risques, maintenance et sauvegarde

## 1. Budget (prix publics relevés en décembre 2026, aucun abonnement souscrit)

| Poste | Pilote actuel | Mise en service recommandée |
|---|---|---|
| Supabase (base + authentification) | Gratuit : 500 Mo, pause après 7 jours d'inactivité, **pas de sauvegarde** | Pro : 25 $/mois (sauvegardes quotidiennes 7 jours, pas de pause) |
| Render (interface statique) | Gratuit | Gratuit (les sites statiques ne se mettent pas en veille) |
| GitHub (code) | Gratuit | Gratuit |
| KoboToolbox (enquêtes hors connexion) | Gratuit (Community, associations) | Gratuit |
| Nom de domaine | — | à chiffrer, sur votre accord |
| SMTP (emails) | — | offre gratuite d'un prestataire (à choisir) |
| Hébergeur certifié HDS | — | devis indispensable avant toute donnée médicale |
| **Total** | **0 $/mois** | **≈ 25 $/mois = 300 $/an** (hors domaine et HDS) |

Le projet `adesep-aims` utilise le 2ᵉ et dernier projet gratuit de l'organisation Supabase (l'autre est `adesep-plateforme`).

## 2. Registre des risques

| # | Risque | Probabilité | Gravité | Mesure |
|---|---|---|---|---|
| R1 | Perte de données (pas de sauvegarde en offre gratuite) | moyenne | élevée | Pilote fictif uniquement ; Supabase Pro avant données réelles ; export hebdomadaire |
| R2 | Pause du projet Supabase après 7 jours sans activité | élevée | moyenne | Le restaurer depuis le tableau de bord ; Pro supprime la pause |
| R3 | Saisie de données réelles pendant le pilote | moyenne | élevée | Bandeau permanent, contrainte médicale, purge avant mise en service |
| R4 | Données de santé sans hébergeur HDS | faible (bloqué) | critique | Contrainte `is_demo` dans la base |
| R5 | Compte compromis | moyenne | élevée | Double authentification, mots de passe ≥ 10, protection des mots de passe divulgués à activer |
| R6 | Activités hors statuts (Éthiopie, Djibouti, aide alimentaire…) | élevée | moyenne | Statut « projet d'implantation », fondement statutaire affiché ; AGE à envisager |
| R7 | Traductions somaliennes inexactes | moyenne | moyenne | Relecture par un locuteur natif avant usage terrain |
| R8 | Dépendance à une seule personne pour l'administration | élevée | élevée | Deux super administrateurs minimum ; manuel ; code documenté |
| R9 | Emails non reçus (fournisseur par défaut) | élevée | faible | Configurer un SMTP |

## 3. Plan de sauvegarde et de restauration

- **Aujourd'hui (offre gratuite)** : aucune sauvegarde automatique. Le schéma est reconstituable à l'identique depuis les migrations du dépôt
  (0001 → 0007) ; les données de démonstration aussi.
- **Avant données réelles** : Supabase Pro (sauvegarde quotidienne conservée 7 jours, restauration depuis le tableau de bord).
- **Complément recommandé** : export hebdomadaire `pg_dump` chiffré vers un stockage de l'association (script à fournir en v0.2),
  test de restauration trimestriel sur un projet de test, consigné dans le registre documentaire.

## 4. Plan de maintenance

| Fréquence | Action |
|---|---|
| Chaque semaine | Vérifier les alertes (stock, échéances, dépenses en attente) ; exporter les tables clés |
| Chaque mois | Analyse de sécurité Supabase (Advisors) ; revue des comptes et rôles ; mise à jour des dépendances (`npm outdated`) |
| Chaque trimestre | Test de restauration ; revue du registre des risques ; purge des journaux > 1 an |
| À chaque modification | Nouvelle migration numérotée (jamais de modification manuelle non versionnée) ; tests `rls_tests.sql` et `smoke_ui.py` |
