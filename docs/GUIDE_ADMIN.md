# Guide administrateur

## Première connexion
1. Aller sur `/admin/` avec l'e-mail et le mot de passe provisoire reçus.
2. Choisir un nouveau mot de passe : 12 caractères minimum, mélangeant au moins 3 types parmi minuscules, majuscules, chiffres et symboles.
3. Activer la double authentification (obligatoire pour les rôles de direction, de secrétariat, de trésorerie, de coordination et d'audit) : scanner le QR code avec Google Authenticator, Microsoft Authenticator, Aegis ou FreeOTP.

Après 5 échecs, le compte est bloqué 15 minutes.

## Demandes reçues
- Chaque formulaire crée une demande avec une référence `ADS-…`. Les demandes d'aide, les signalements, les réclamations et les demandes RGPD sont **confidentielles** : seuls le Président, le Directeur exécutif et le super-administrateur les voient.
- Changer le statut, assigner une personne (avec un e-mail facultatif), ajouter une note interne.
- « Créer la fiche correspondante » transforme une adhésion en membre, une candidature de bénévole en bénévole, une proposition de partenariat en partenaire, un don de matériel en stock.
- « Supprimer définitivement » sert au droit à l'effacement. « Appliquer les durées de conservation » purge les demandes arrivées à échéance (cette purge est aussi faite à chaque redémarrage).

## Modules
Chaque module offre la recherche, l'ajout, la modification, la suppression (selon le rôle), l'export CSV ou Excel et l'import CSV. **Bénéficiaires : aucune donnée médicale.** Un responsable d'antenne ne voit que les données de son antenne.

## Rôles
| Rôle | Accès principal |
|---|---|
| Super-administrateur | Tout, y compris utilisateurs, jetons API, restauration |
| Président | Tout sauf la création de super-administrateurs |
| Directeur exécutif | Tous les modules et les demandes confidentielles ; pas d'utilisateurs ni de sauvegardes |
| Secrétaire générale | Membres, bénévoles, documents, communications, événements, demandes non confidentielles, pages |
| Trésorier | Finances, donateurs, subventions, campagnes |
| Coordinateur international | Antennes, projets, partenaires, financeurs, logistique, stocks, bénéficiaires |
| Responsable d'antenne | Projets, tâches, bénévoles, bénéficiaires et indicateurs de **son** antenne |
| Responsable de projet | Projets, tâches, indicateurs |
| Gestionnaire de dossiers | Demandes, bénéficiaires, tâches |
| Bénévole | Lecture de ses tâches et des événements |
| Partenaire | Lecture des projets et des indicateurs |
| Auditeur | Lecture et export de tout, sans aucune modification |

## Site
- **Pages** : texte en Markdown (`## titre`, `**gras**`, `- liste`, `[lien](/fr/contact)`, tableaux). Statuts : publié, publié à confirmer (bandeau d'avertissement) ou brouillon.
- **Traductions** : modifier les libellés en anglais, en somali et en arabe. Les traductions somali et arabe doivent être relues par un locuteur natif.
- **Projets, campagnes et événements** n'apparaissent sur le site que si « Afficher sur le site » est coché. **Actualités** : module Communications, canal « site », statut « publié ».

## Sauvegardes
Administration → Sauvegarde → Télécharger : à conserver dans un dossier à accès restreint. La restauration remplace toutes les données et demande de taper RESTAURER.

## Ce qu'il ne faut jamais faire
- Saisir des diagnostics, des traitements ou des documents médicaux.
- Publier une photo identifiable d'enfant sans autorisation écrite.
- Inscrire un numéro RNA ou SIRET avant réception du document officiel (variables `RNA_NUMBER` et `SIRET_NUMBER`).

## Adhérents (nouveau)
- Passer la fiche au statut **validé** attribue automatiquement le numéro `ADS-M-AAAA-NNNN`, une validité au 31 décembre et un jeton de carte.
- **Cotisations** : enregistrer chaque paiement (année, montant, devise, date, mode, référence). Payer une année prolonge la validité jusqu'au 31 décembre de cette année.
- **Carte d'adhérent** et **attestation** : à imprimer ou enregistrer en PDF depuis le navigateur. Le QR code ouvre `/verif/…`, qui n'affiche que le numéro et la validité.

## Finances (nouveau)
- Saisir le montant **dans sa devise** avec le taux de change du jour et sa date ; le montant en euros est calculé.
- Au-delà de 1 000 € (variable `FIN_DOUBLE_VALIDATION_EUR`), l'opération est « à valider » : une **autre personne** (président, trésorier, directeur exécutif) doit la valider.
