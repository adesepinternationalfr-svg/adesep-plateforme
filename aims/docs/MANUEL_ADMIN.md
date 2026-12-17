# Manuel administrateur — AIMS

## 1. Devenir super administrateur (une seule fois)

1. Créez votre compte sur https://adesep-aims.onrender.com/#/login (« Créer un compte »), mot de passe de 10 caractères minimum.
2. Confirmez l'adresse via l'email. Si le lien affiche « page introuvable », le compte est quand même confirmé.
3. Dans Supabase → SQL Editor, exécutez (en remplaçant l'adresse si besoin) :

```sql
insert into user_roles(user_id, role_code)
select id, 'super_admin' from profiles where email = 'adesepinternational.fr@gmail.com';
```

4. Reconnectez-vous, puis « Mon compte » → activez la double authentification.

## 2. Ajouter un utilisateur

1. La personne crée son compte sur la page de connexion.
2. Menu « Administration » → choisissez la personne, le rôle et l'implantation → « Attribuer ».
3. Rôles globaux (direction, auditeur, super administrateur) : laisser « Toutes les implantations ».
4. Une personne peut cumuler plusieurs rôles (ex. responsable d'antenne + comptable) pendant le démarrage —
   attention : elle ne pourra jamais valider ses propres demandes.

## 3. Retirer un accès

« Administration » → croix sur le rôle (effet immédiat), ou « Désactiver » le compte (tous les accès coupés).

## 4. Implantations et départements

- « Référentiels → Implantations » : ajouter une ville, un pays, une antenne. Statut « enregistrée » uniquement avec justificatif.
- Les 25 départements sont des fonctions ; les responsables restent « À CONFIRMER » jusqu'à décision du Bureau.

## 5. Formulaires

- Bibliothèque : 9 modèles intégrés (dont 2 issus du kit Laascaanood en somali). Objectif : 220.
- Remplir → brouillon → soumettre → une autre personne valide ou retourne avec commentaire → archiver.
- Impression A4 / PDF : bouton « Imprimer / PDF » puis « Enregistrer au format PDF » dans le navigateur.

## 6. Avant l'utilisation réelle (checklist)

- [ ] Validation de ce pilote par le fondateur
- [ ] Configuration emails et URL dans Supabase (voir SECURITE.md §4)
- [ ] Passage Supabase Pro (sauvegardes) et Render Starter — sur votre accord
- [ ] Purge des données fictives : appliquer `0006_purge_demo_function.sql` puis `select purge_demo_data();`
- [ ] Supprimer les comptes de test `*@example.invalid` (Authentication → Users)
- [ ] Registre RGPD et AIPD ; aucune donnée médicale réelle sans hébergeur HDS
