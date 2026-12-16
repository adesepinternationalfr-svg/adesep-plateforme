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

## Assemblées et conseils (nouveau)
1. **Préparer** : type (AGO, AGE, CA), date, lieu, ordre du jour.
2. **Convoquer** : un e-mail par membre ayant le droit de vote (adhésion validée et à jour à la date de la réunion, hors membres d'honneur). Une alerte apparaît si la convocation part moins de 15 jours avant (art. 16).
3. **Feuille de présence** : présent, représenté (avec le mandataire, 2 procurations au maximum) ou absent.
4. **Votes** : saisir pour, contre et abstentions. Le résultat est calculé sur les présents et représentés : majorité simple (art. 16), deux tiers pour modifier les statuts ou dissoudre (art. 17 et 18).
5. **Projet de PV** : à relire, imprimer et faire signer par le Président et la Secrétaire générale. Ranger ensuite le PV signé dans le module Documents.

## Dossiers humanitaires (nouveau)
Étapes : 1 réception → 2 évaluation → 3 recherche de solutions → 4 décision → 5 mise en œuvre → 6 suivi → 7 clôture → 8 archivage. Chaque changement d'étape est enregistré dans l'historique. Pour un enfant, l'autorisation parentale est exigée avant la mise en œuvre. La clôture exige une évaluation des résultats. **Aucune donnée médicale.**

## Éthique (nouveau)
Registre des risques, incidents et plaintes, conflits d'intérêts : réservés au Président, au Directeur exécutif (sans suppression) et à l'auditeur (lecture). Une personne mise en cause ne doit ni instruire ni consulter le dossier qui la concerne.

## Calendrier des obligations
Menu « Calendrier des obligations ». Saisissez chaque obligation avec son fondement (article des statuts, texte de loi, convention) et sa date. Le tableau de bord signale les échéances à moins de 30 jours et les retards. Rien n'est pré-rempli : chaque date doit être vérifiée. Un responsable d'antenne ne voit que les obligations de son antenne.

## Ressources humaines
Menu « Ressources humaines », réservé à la présidence, à la direction et au super-administrateur. Ne saisissez jamais de numéro de sécurité sociale, de pièce d'identité ni de donnée de santé : indiquez seulement la référence du dossier rangé dans un espace sécurisé.

## Espaces personnels (adhérents et bénévoles)
Menu « Espaces personnels ». Choisissez « Adhérent » ou « Bénévole », indiquez le n° de la fiche et cliquez « Inviter ». La fiche doit avoir une adresse e-mail ; pour un adhérent, l'adhésion doit être validée. Le lien d'activation est valable 7 jours et ne sert qu'une fois. Tant que l'envoi d'e-mails n'est pas configuré, transmettez vous-même le lien affiché, directement à la personne. Le bouton « Désactiver » coupe l'accès immédiatement. Dans son espace, la personne ne voit que sa propre situation et ne peut rien modifier : une correction se demande par le formulaire « droits sur les données ».

## Pages traduites
Chaque page existe en français, anglais, somali et arabe (sauf les statuts, uniquement en français). Les traductions se modifient dans « Pages », comme la version française. Modifier la version française ne met pas à jour les traductions : pensez à reporter le changement dans chaque langue. Les traductions somali et arabe doivent être relues par des locuteurs natifs avant la mise en ligne publique.
