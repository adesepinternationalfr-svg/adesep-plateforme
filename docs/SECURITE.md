# Rapport de sécurité et de conformité

## Mesures en place (testées)
| Risque | Mesure |
|---|---|
| Vol de mots de passe | bcrypt (coût 12) ; aucun mot de passe prédéfini ; mot de passe provisoire aléatoire à changer à la première connexion ; 12 caractères minimum |
| Prise de contrôle d'un compte | 2FA (TOTP) obligatoire pour les rôles sensibles ; verrouillage 15 min après 5 échecs ; limite de 20 tentatives par adresse et par quart d'heure |
| CSRF | Jeton de session vérifié sur tous les formulaires publics et d'administration |
| XSS | Échappement automatique Jinja2 ; Markdown sans HTML brut ; liens `javascript:` neutralisés ; Content-Security-Policy stricte (aucun script en ligne, aucun domaine tiers) |
| Injection SQL | Requêtes paramétrées SQLAlchemy uniquement |
| Spam et robots | Champ piège, délai minimal signé, 20 envois par heure et par adresse |
| Accès excessifs | 12 rôles en moindre privilège ; modules sensibles (bénéficiaires, donateurs, finances, demandes confidentielles) accordés nominativement ; cloisonnement par antenne |
| Traçabilité | Journal : connexions, échecs, consultations de dossiers sensibles, modifications, exports, suppressions, restaurations |
| Fuite par l'API | Lecture seule, jetons hachés et révocables ; membres, bénévoles, bénéficiaires et donateurs jamais exposés |
| Cookies | Un seul cookie de session, signé, HttpOnly, SameSite=Lax, Secure en production, durée 8 h |
| En-têtes | HSTS, X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy ; administration en no-store et noindex |
| Adresses IP | Jamais stockées en clair (empreinte salée et tronquée) |
| Secrets | Uniquement en variables d'environnement ; `.env` exclu du dépôt |

## RGPD
- Consentement explicite sur chaque formulaire ; durée de conservation par formulaire, avec purge automatique au démarrage et purge manuelle.
- Formulaire d'exercice des droits ; suppression définitive possible depuis l'administration.
- Signalement anonyme possible : nom et e-mail effacés avant l'enregistrement.
- Hébergement dans l'UE (Render Francfort, Supabase Francfort). Render et Supabase sont des sociétés américaines : un contrat de sous-traitance (DPA) est à accepter dans leurs consoles. **À faire valider.**
- Registre des traitements et analyse d'impact (AIPD) : **à rédiger avant l'ouverture des dossiers humanitaires complets.**

## Données médicales et données d'enfants
- **Aucune donnée médicale n'est collectée** : la demande d'aide est un formulaire de pré-orientation, et les fiches bénéficiaires interdisent les informations médicales.
- Le module de coordination médicale (section 27) ne doit être ouvert qu'après AIPD, choix d'un hébergeur certifié HDS (Render et Supabase ne le sont pas pour cet usage) et validation juridique.
- Formulaires réservés aux adultes ; politique de protection de l'enfance publiée ; canal de signalement confidentiel.

## Points de vigilance
1. Offre gratuite Supabase : pas de sauvegarde automatique → la sauvegarde hebdomadaire chiffrée GitHub doit être activée dès la mise en ligne.
2. Les sauvegardes JSON téléchargées contiennent des données personnelles : à stocker dans un espace à accès restreint, jamais dans un dossier partagé.
3. Le fichier Drive `00_ETAT_DOSSIER_14-07-2026` contient les dates de naissance des dirigeants : en restreindre l'accès.
4. Procédure en cas d'incident : révoquer les jetons API, réinitialiser les comptes concernés, consulter le journal, puis notifier la CNIL sous 72 h en cas de violation de données personnelles.
