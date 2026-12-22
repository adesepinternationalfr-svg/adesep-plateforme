"""Contenu initial des pages (français). Modifiable ensuite depuis l'administration.

Règles : rien d'inventé. Tout ce qui n'est pas prouvé est marqué « À CONFIRMER ».
"""
from pathlib import Path

STATUTS_MD = (Path(__file__).parent / "content" / "statuts.md").read_text(encoding="utf-8")

ID_ADMIN = """| | |
|---|---|
| Dénomination | ADESEP INTERNATIONAL |
| Forme | Association loi 1901 — déclaration déposée, en attente du récépissé |
| Siège | 6 Cours de Bohème, 35200 Rennes, France |
| Assemblée générale constitutive | 11 juillet 2026, Rennes |
| Déclaration en préfecture | Déposée le 15 décembre 2026 sur Service Public (réf. A-6-O0FTVDNWW) |
| Récépissé de déclaration | En attente |
| Numéro RNA | En attente de confirmation officielle |
| SIRET | À compléter après attribution |
| Publication au JOAFE | En attente |
"""

POLES = [
    # (titre, fondement dans les statuts du 11 juillet 2026, activités) — les activités marquées « (art. 2, 8°) »
    # ne reposent que sur la mission générale n° 8 : à faire valider par le Bureau avant publication définitive.
    ("Pôle 1 — Santé et handicap", "Statuts art. 2, missions 2 et 4",
     "Santé maternelle, infantile et communautaire ; défense des droits et inclusion des personnes handicapées (paralysie cérébrale, autisme, handicap physique et intellectuel) ; rééducation ; prévention ; accompagnement vers une prise en charge spécialisée ; collecte de matériel médical ; projets de centres spécialisés."),
    ("Pôle 2 — Solidarité humanitaire", "Statuts art. 2, missions 3, 4 et 8",
     "Soutien aux personnes vulnérables et aux mères isolées ; lutte contre la pauvreté ; aide alimentaire et intervention humanitaire (art. 2, 8°)."),
    ("Pôle 3 — Éducation et formation", "Statuts art. 2, mission 1",
     "Éducation et alphabétisation, en particulier des femmes et des jeunes ; soutien scolaire ; apprentissage du français ; formation des parents et aidants."),
    ("Pôle 4 — Emploi et entrepreneuriat", "Statuts art. 2, mission 3",
     "Autonomisation économique des femmes et des personnes vulnérables ; insertion ; accompagnement administratif ; information sur les dispositifs de microcrédit autorisés."),
    ("Pôle 5 — Environnement et développement durable", "Statuts art. 2, missions 5 et 8",
     "Protection de l'environnement ; lutte contre la désertification ; préservation des ressources naturelles ; reboisement ; sensibilisation climatique."),
    ("Pôle 6 — Eau, agriculture et sécurité alimentaire", "Statuts art. 2, missions 5 et 8",
     "Préservation des ressources en eau ; sécurité alimentaire ; agriculture durable (art. 2, 8°)."),
    ("Pôle 7 — Culture, sport et inclusion", "Statuts art. 2, missions 4 et 6",
     "Inclusion sociale ; mobilisation et structuration de la diaspora somalienne de France ; échanges interculturels ; activités culturelles et sportives (art. 2, 8°)."),
    ("Pôle 8 — Coopération internationale", "Statuts art. 2, mission 7 ; art. 4",
     "Coopération et échanges entre la France et l'Afrique de l'Est ; partenariats avec fondations, universités, hôpitaux et institutions ; coordination des antennes."),
    ("Pôle 9 — Recherche et innovation", "Statuts art. 2, mission 8",
     "Recensement des besoins ; évaluation des programmes ; innovation sociale et solutions numériques (art. 2, 8°)."),
]

MISSIONS_MD = "Nos activités sont organisées en neuf pôles. Chaque pôle renvoie à la mission des statuts du 11 juillet 2026 qui le fonde. Les activités notées « (art. 2, 8°) » relèvent de la mission générale de solidarité et de développement durable.\n\n" + "\n\n".join(
    f"### {t}\n*Fondement : {ref}.*\n\n{txt}" for t, ref, txt in POLES)

NOT_YET = "\n\n> Cette rubrique sera alimentée dès que des éléments vérifiés seront disponibles. Nous ne publions aucun résultat qui n'a pas eu lieu."

# slug: (titre, rubrique, résumé, corps markdown, statut)
PAGES: dict[str, tuple[str, str, str, str, str]] = {
    "accueil": ("ADESEP INTERNATIONAL", "", "Solidarité, santé, éducation et développement durable, de Rennes à l'Afrique de l'Est.",
                "ADESEP INTERNATIONAL est une association loi 1901 dont la déclaration a été déposée en décembre 2026 ; son siège est à Rennes. Elle agit en France et à l'international, notamment dans la région d'Awdal, au Somaliland et plus largement en Afrique de l'Est.", "publie"),
    "qui-sommes-nous": ("Qui sommes-nous ?", "association", "Une association franco-somalienne au service du développement humain.",
        "ADESEP INTERNATIONAL a pour objet le développement social, éducatif, sanitaire et environnemental des populations défavorisées, en France et à l'international, notamment dans la région d'Awdal et au Somaliland (article 2 des statuts).\n\n## Identité administrative\n\n" + ID_ADMIN, "publie"),
    "notre-histoire": ("Notre histoire", "association", "De l'assemblée constitutive à aujourd'hui.",
        "- **11 juillet 2026** : assemblée générale constitutive à Rennes, adoption des statuts initiaux.\n- **Décembre 2026** : dépôt de la déclaration de création sur Service Public (15 décembre 2026, réf. A-6-O0FTVDNWW). En attente du récépissé et du numéro RNA.\n\n*Récit fondateur : À CONFIRMER par le Bureau.*", "a_confirmer"),
    "vision-et-valeurs": ("Notre vision et nos valeurs", "association", "Dignité, inclusion, transparence.",
        "Nos valeurs découlent de l'article 2 des statuts : solidarité internationale, inclusion sociale, défense des droits des personnes handicapées, développement durable, réduction des inégalités.\n\n- **Dignité** : nous ne publions aucune image ou information qui pourrait nuire aux personnes accompagnées.\n- **Non-discrimination** : nos actions s'adressent à toute personne, sans distinction.\n- **Transparence** : comptes et rapports publiés dès qu'ils sont approuvés.\n- **Protection des enfants** : politique dédiée et canal de signalement confidentiel.\n\n*Formulation définitive : À CONFIRMER par le Conseil d'administration.*", "a_confirmer"),
    "gouvernance": ("Notre gouvernance", "association", "Assemblée générale, Conseil d'administration, Bureau, Directeur exécutif.",
        "Selon les statuts :\n\n- **Assemblée générale** (art. 16 et 17) : tous les membres à jour de cotisation ; se réunit au moins une fois par an.\n- **Conseil d'administration** (art. 10) : 3 à 15 membres élus pour deux ans ; se réunit au moins quatre fois par an.\n- **Bureau** (art. 11 et 12) : gestion courante.\n- **Directeur exécutif** (art. 13) : gestion opérationnelle sous l'autorité du Président ; signe les contrats, conventions et demandes de subventions.\n\n## Bureau\n\n| Fonction | Nom |\n|---|---|\n| Président | Ibrahim Ali BOGAREH |\n| Secrétaire générale | Kadra Abdi AHMED |\n| Trésorier | Rashid Bulo AHMED |\n\n*Composition du Conseil d'administration : À CONFIRMER.*", "publie"),
    "organigramme": ("Notre organigramme", "association", "Qui fait quoi.",
        "```\nAssemblée générale\n   └── Conseil d'administration (3 à 15 membres)\n          └── Bureau : Président · Secrétaire générale · Trésorier\n                 └── Directeur exécutif (si nommé, art. 13)\n                        ├── Coordination des programmes\n                        └── Antennes (art. 4) : ouvertes par le CA, rendent compte au Directeur exécutif\n```\n\n*Postes opérationnels nominatifs : À CONFIRMER.*", "a_confirmer"),
    "statuts": ("Nos statuts", "association", "Texte intégral des 21 articles — statuts adoptés le 11 juillet 2026 (version 2.0).",
        STATUTS_MD + "\n\n## Règlement intérieur\n\nLe règlement intérieur (22 articles) a été adopté le 11 juillet 2026. Seuls les articles 17 à 22 sont disponibles sous forme numérique à ce jour ; le texte complet sera publié après vérification. *À CONFIRMER.*", "publie"),
    "missions": ("Nos missions", "actions", "Neuf pôles d'action fondés sur l'article 2 des statuts.", MISSIONS_MD, "publie"),
    "programmes": ("Nos programmes", "actions", "AMIRA HOPE, MAILA, Centre de Borama, Mère, Enfant et Handicap.",
        "## AMIRA HOPE\nProgramme d'accompagnement des enfants atteints de paralysie cérébrale : présentation, objectifs médicaux et sociaux, recherche de partenaires hospitaliers, financement des soins, rééducation, accompagnement familial, suivi des résultats. [Voir le programme](/{lang}/programme/amira-hope)\n\n"
        "## MAILA\nAccompagnement médical et recherche de prise en charge spécialisée. [Voir le programme](/{lang}/programme/maila)\n\n"
        "## Centre pour enfants handicapés à Borama\nProjet en phase d'étude. [Voir le projet](/{lang}/programme/centre-borama)\n\n"
        "## Programme permanent Mère, Enfant et Handicap\nCadre réutilisable pour accompagner des familles dans plusieurs pays. [Voir le programme](/{lang}/programme/mere-enfant-handicap)", "publie"),
    "prog-amira-hope": ("AMIRA HOPE", "programme", "Accompagnement des enfants atteints de paralysie cérébrale.",
        "## Présentation\nAMIRA HOPE accompagne des enfants atteints de paralysie cérébrale et leurs familles. *Le programme est porté par ADESEP INTERNATIONAL ; il a ses propres documents et n'est jamais mélangé avec MAILA.*\n\n## Objectifs médicaux et sociaux\n*À CONFIRMER par la direction du programme.*\n\n## Recherche de partenaires hospitaliers\nNous recherchons des établissements de santé et des équipes de rééducation. [Proposer un partenariat](/{lang}/formulaire/partenariat)\n\n## Financement des soins\nLes dons en ligne ne sont pas encore ouverts. [Faire une promesse de don](/{lang}/formulaire/don)\n\n## Rééducation et accompagnement familial\n*Modalités : À CONFIRMER.*\n\n## Suivi des résultats\nLes indicateurs seront publiés lorsqu'ils seront mesurés." + NOT_YET + "\n\n> Aucune photographie, identité complète ou information médicale individuelle n'est publiée sans autorisation écrite.", "a_confirmer"),
    "prog-maila": ("MAILA", "programme", "Accompagnement médical et recherche de prise en charge spécialisée.",
        "MAILA accompagne un jeune enfant dans la recherche de soins spécialisés à l'international. *Dossier distinct d'AMIRA HOPE.*\n\n## Ce que nous faisons\n- Recherche d'établissements capables d'assurer la prise en charge.\n- Recherche de financements.\n- Accompagnement administratif de la famille.\n\n> Aucune information médicale individuelle n'est publiée." + NOT_YET, "a_confirmer"),
    "prog-centre-borama": ("Centre pour enfants handicapés à Borama", "programme", "Projet en phase d'étude.",
        "| Volet | État |\n|---|---|\n| Étude de faisabilité | À lancer |\n| Terrains disponibles | Sous réserve de vérification |\n| Projet architectural | À concevoir |\n| Construction | Non commencée |\n| Équipements médicaux | Collecte à organiser |\n| Formation des mères | À concevoir |\n| Rééducation | À concevoir |\n| Personnel | À définir |\n| Budget prévisionnel | À établir |\n| Recherche de financements | En cours de structuration |\n| Partenariats universitaires | Recherchés |\n| Collecte de matériel | [Donner du matériel](/{lang}/formulaire/don_materiel) |\n\n*Aucun élément de ce tableau ne décrit une réalisation achevée.*", "a_confirmer"),
    "prog-mere-enfant-handicap": ("Programme Mère, Enfant et Handicap", "programme", "Un cadre réutilisable, pays par pays.",
        "Ce programme permanent sert de cadre commun pour accompagner des mères et des enfants en situation de handicap dans plusieurs pays : pré-orientation, accompagnement social, recherche de prise en charge, formation des aidants, suivi.\n\nChaque bénéficiaire est suivi dans l'espace de gestion sous un **code dossier**, sans donnée médicale. [Demander une aide](/{lang}/formulaire/aide)", "a_confirmer"),
    "projets": ("Nos projets", "actions", "Les projets validés par le Conseil d'administration.", "", "publie"),
    "campagnes": ("Nos campagnes", "actions", "Campagnes de sensibilisation et de collecte.", "", "publie"),
    "interventions": ("Nos interventions géographiques", "actions", "France, Somaliland, Éthiopie, Djibouti, Afrique de l'Est.",
        "Selon l'article 2 des statuts, l'association agit en France et à l'international, notamment dans la région d'Awdal et au Somaliland (Corne de l'Afrique). L'article 7 de l'objet vise les échanges entre la France et les pays d'Afrique de l'Est ; l'article 4 permet d'ouvrir des antennes, notamment en Somaliland."
        "\n\n[Voir nos antennes](/{lang}/antennes)", "publie"),
    "antennes": ("Nos antennes", "actions", "Opérationnelles, en préparation, projets d'implantation.",
        "Conformément à l'article 4 des statuts, les antennes sont ouvertes par décision du Conseil d'administration et agissent sous l'autorité du siège central. Une antenne n'est présentée comme enregistrée localement que sur justificatif.", "publie"),
    "partenaires": ("Nos partenaires", "actions", "Partenariats formalisés uniquement.",
        "Seuls les partenaires ayant signé une convention avec ADESEP INTERNATIONAL figurent ici. À ce jour, aucune convention n'est publiée." + "\n\n[Proposer un partenariat](/{lang}/formulaire/partenariat)", "publie"),
    "actualites": ("Nos actualités", "infos", "", "", "publie"),
    "evenements": ("Nos événements", "infos", "", "", "publie"),
    "impact": ("Notre impact", "transparence", "Résultats réellement obtenus, distingués des objectifs.",
        "Les chiffres ci-dessous sont calculés automatiquement à partir des données enregistrées par l'association. Ils sont **agrégés et anonymes**. Les résultats réalisés sont toujours distingués des objectifs. Tant qu'aucune action n'a été enregistrée, les compteurs restent à zéro : nous ne publions aucun résultat qui n'a pas eu lieu.", "publie"),
    "hors-connexion": ("Vous êtes hors connexion", "", "", "Cette page n'est pas disponible sans connexion internet. Les pages déjà consultées restent accessibles. Les formulaires ne peuvent être envoyés qu'en ligne.", "publie"),
    "publications": ("Nos publications", "infos", "", "Études, notes et plaquettes." + NOT_YET, "publie"),
    "rapports-annuels": ("Nos rapports annuels", "transparence", "",
        "Le premier rapport d'activité sera publié après la première Assemblée générale ordinaire (article 16 des statuts)." + NOT_YET, "publie"),
    "transparence": ("Transparence financière", "transparence", "Comment nous rendons compte.",
        "- Comptabilité annuelle : compte de résultat, bilan et annexe (article 15).\n- Comptabilité distincte par établissement (article 15) ; les antennes rendent compte au Directeur exécutif (article 4).\n- Certification par un commissaire aux comptes lorsque les seuils légaux sont atteints.\n- Les comptes approuvés seront publiés ici." + NOT_YET, "publie"),
    "appels-a-projets": ("Appels à projets", "agir", "", "Aucun appel à projets n'est ouvert actuellement. [Proposer un projet](/{lang}/formulaire/projet)", "publie"),
    "recrutement": ("Recrutement", "agir", "", "Aucune offre n'est publiée actuellement. [Candidature spontanée](/{lang}/formulaire/candidature) · [Demande de stage](/{lang}/formulaire/stage)", "publie"),
    "benevolat": ("Bénévolat", "agir", "Donnez de votre temps et de vos compétences.", "[Devenir bénévole](/{lang}/formulaire/benevolat)", "publie"),
    "adhesion": ("Adhésion", "agir", "Rejoindre l'association.",
        "Les catégories de membres sont définies par l'article 6 des statuts : fondateurs, actifs, bienfaiteurs, membres d'honneur. L'adhésion comme membre actif suppose une demande écrite, l'adhésion aux statuts et au règlement intérieur et le paiement de la cotisation (article 7). Le Bureau statue sur chaque demande.\n\n**Montant de la cotisation : fixé par l'Assemblée générale — À CONFIRMER.**\n\n[Demander à adhérer](/{lang}/formulaire/adhesion)", "publie"),
    "faire-un-don": ("Faire un don", "agir", "Soutenir nos programmes.",
        "**Le paiement en ligne n'est pas encore ouvert.** Il sera activé après validation de la déclaration de l'association, de son compte bancaire et des conditions du prestataire de paiement (HelloAsso ou Stripe).\n\nL'éligibilité aux réductions d'impôt n'a pas encore été vérifiée : nous ne pouvons pas promettre de reçu fiscal.\n\nEn attendant, vous pouvez nous faire part de votre intention de don : [promesse de don](/{lang}/formulaire/don).", "publie"),
    "donner-du-materiel": ("Donner du matériel", "agir", "Fauteuils, lits médicalisés, matériel scolaire, ordinateurs…", "[Proposer un don de matériel](/{lang}/formulaire/don_materiel)", "publie"),
    "demander-une-aide": ("Demander une aide", "agir", "Formulaire de pré-orientation.",
        "Ce formulaire permet une première orientation. **N'envoyez aucun document médical** : l'espace sécurisé pour les dossiers médicaux n'est pas ouvert. [Demander une aide](/{lang}/formulaire/aide)", "publie"),
    "proposer-un-partenariat": ("Proposer un partenariat", "agir", "", "[Formulaire de partenariat](/{lang}/formulaire/partenariat)", "publie"),
    "presse": ("Espace presse", "infos", "", "Contact : presse@adesep-international.org *(adresse active sous réserve de l'ouverture du domaine)*. [Contact presse](/{lang}/formulaire/presse)", "publie"),
    "faq": ("Questions fréquentes", "infos", "",
        "### L'association est-elle déclarée ?\nLa déclaration de création a été déposée le 15 décembre 2026. Nous attendons le récépissé de la préfecture et le numéro RNA, qui seront publiés dès leur réception.\n\n### Puis-je faire un don en ligne ?\nPas encore. Vous pouvez faire une promesse de don.\n\n### Mon don est-il déductible des impôts ?\nCe n'est pas encore vérifié. Nous ne délivrons pas de reçu fiscal pour l'instant.\n\n### Comment adhérer ?\nRemplissez le formulaire d'adhésion ; le Bureau statue sur votre demande (article 7 des statuts).\n\n### Que faites-vous de mes données ?\nVoir la [politique de confidentialité](/{lang}/confidentialite).", "publie"),
    "contact": ("Contact", "infos", "", "ADESEP INTERNATIONAL — 6 Cours de Bohème, 35200 Rennes, France.\n\n[Écrire à l'association](/{lang}/formulaire/contact)", "publie"),
    "mentions-legales": ("Mentions légales", "legal", "",
        "## Éditeur\nADESEP INTERNATIONAL, association loi 1901 (déclaration déposée le 15 décembre 2026, récépissé en attente), 6 Cours de Bohème, 35200 Rennes, France.\n\nDirecteur de la publication : Ibrahim Ali BOGAREH, Président.\n\nNuméro RNA : en attente de confirmation officielle. SIRET : à compléter après attribution.\n\n## Hébergement\nApplication : Render Services, Inc., San Francisco, États-Unis (région de déploiement : Francfort, Allemagne). Base de données : Supabase Inc. (région : Union européenne). *À CONFIRMER lors de la mise en ligne.*\n\n## Propriété intellectuelle\nLes textes et le logo d'ADESEP INTERNATIONAL ne peuvent être reproduits sans autorisation.", "a_confirmer"),
    "confidentialite": ("Politique de confidentialité", "legal", "",
        "## Responsable du traitement\nADESEP INTERNATIONAL, représentée par son Président. Contact : formulaire « Exercer vos droits ».\n\n## Données collectées et finalités\n| Formulaire | Finalité | Base légale | Conservation |\n|---|---|---|---|\n| Adhésion | Gestion des membres | Contrat (adhésion) | Durée de l'adhésion + 3 ans |\n| Bénévolat, candidature, stage | Recrutement de bénévoles et salariés | Intérêt légitime / mesures précontractuelles | 3 ans |\n| Demande d'aide | Pré-orientation | Consentement | 2 ans |\n| Partenariat, contact, presse, documentation | Réponse à la demande | Intérêt légitime | 3 ans |\n| Don, don de matériel | Suivi des dons | Intérêt légitime | 3 ans (6 ans pour les pièces comptables) |\n| Signalement | Traitement des alertes | Obligation légale / intérêt légitime | 5 ans |\n| Newsletter | Information | Consentement | Jusqu'au désabonnement |\n\n## Données sensibles\nAucune donnée de santé n'est collectée en ligne à ce jour. Un espace médical sécurisé ne sera ouvert qu'après analyse d'impact (AIPD) et choix d'un hébergeur certifié HDS.\n\n## Destinataires et transferts\nSeules les personnes habilitées de l'association accèdent aux données. Hébergement de la base de données dans l'Union européenne. Les antennes hors UE n'accèdent qu'aux dossiers de leur zone ; tout transfert hors UE est encadré (clauses contractuelles types). *À CONFIRMER.*\n\n## Vos droits\nAccès, rectification, effacement, opposition, limitation, portabilité : [formulaire dédié](/{lang}/formulaire/rgpd). Réclamation possible auprès de la CNIL (cnil.fr).\n\n## Sécurité\nChiffrement HTTPS, mots de passe hachés, double authentification pour les administrateurs, journal des accès, sauvegardes.", "a_confirmer"),
    "protection-enfants": ("Politique de protection des enfants", "legal", "",
        "ADESEP INTERNATIONAL s'engage à protéger tous les enfants avec lesquels elle est en contact.\n\n- Aucune photographie identifiable d'enfant sans autorisation écrite des représentants légaux, et jamais en situation de vulnérabilité.\n- Aucune identité complète ni information médicale d'enfant publiée.\n- Les formulaires en ligne sont réservés aux adultes.\n- Toute personne intervenant auprès d'enfants s'engage à respecter un code de conduite *(À CONFIRMER par le Conseil d'administration)*.\n- Toute inquiétude peut être signalée de façon confidentielle : [signalement](/{lang}/formulaire/signalement).\n\nEn cas de danger immédiat : 112. En France, enfance en danger : 119.", "a_confirmer"),
    "cookies": ("Politique de gestion des cookies", "legal", "",
        "Ce site n'utilise **aucun cookie publicitaire ni de mesure d'audience tiers**.\n\n| Cookie | Usage | Durée |\n|---|---|---|\n| `adesep_session` | Sécurité des formulaires (jeton anti-falsification), langue, connexion à l'espace de gestion | Session / 8 h |\n\nCes cookies sont strictement nécessaires et ne requièrent pas de consentement. Les statistiques de fréquentation sont comptées sans cookie et sans conserver d'adresse IP.", "publie"),
    "signalement": ("Signalement et réclamations", "legal", "",
        "- [Faire une réclamation](/{lang}/formulaire/reclamation)\n- [Signalement confidentiel](/{lang}/formulaire/signalement) : fraude, protection de l'enfance, harcèlement, conflit d'intérêts. Anonymat possible.\n\nSeules les personnes habilitées (Président, Directeur exécutif) lisent les signalements.", "publie"),
}

PROGRAM_SLUGS = {"amira-hope": "prog-amira-hope", "maila": "prog-maila", "centre-borama": "prog-centre-borama",
                 "mere-enfant-handicap": "prog-mere-enfant-handicap"}

NAV = [
    ("L'association", ["qui-sommes-nous", "notre-histoire", "vision-et-valeurs", "gouvernance", "organigramme", "statuts"]),
    ("Nos actions", ["missions", "programmes", "projets", "campagnes", "interventions", "antennes", "partenaires"]),
    ("S'informer", ["impact", "actualites", "evenements", "publications", "rapports-annuels", "transparence", "presse", "faq"]),
    ("Agir", ["faire-un-don", "donner-du-materiel", "adhesion", "benevolat", "recrutement", "appels-a-projets", "demander-une-aide", "proposer-un-partenariat"]),
]
FOOTER_LEGAL = ["mentions-legales", "confidentialite", "protection-enfants", "cookies", "signalement", "contact"]

DEFAULT_ANTENNAS = [
    # nom, pays, ville, statut — aucune n'est déclarée « enregistrée »
    ("Siège — Rennes", "France", "Rennes", "opérationnelle"),
    ("Antenne Borama", "Somaliland", "Borama", "projet d'implantation"),
    ("Antenne Laascaanood", "Somaliland", "Laascaanood", "projet d'implantation"),
    ("Antenne Djibouti", "Djibouti", "Djibouti", "projet d'implantation"),
    ("Antenne Jijiga", "Éthiopie", "Jijiga", "projet d'implantation"),
    ("Antenne Dire Dawa", "Éthiopie", "Dire Dawa", "projet d'implantation"),
]


# Visuels des axes d'action (illustrations fournies par l'association, découpées en cartes).
# Les logos d'organismes tiers (CAF, France Travail/Pôle emploi, Assurance Maladie, CDAS, République française)
# présents sur trois visuels ont été floutés : aucun partenariat n'est revendiqué.
VISUELS_FR = [
    ("fr_orientation", "Information et orientation", "Orientation vers les services sociaux, de santé et d'emploi"),
    ("fr_administratif", "Aide administrative", "Aide pour constituer un dossier et remplir des formulaires"),
    ("fr_alphabetisation", "Alphabétisation et français", "Cours pour lire, écrire, comprendre et parler le français"),
    ("fr_emploi", "Emploi et insertion professionnelle", "CV, lettre de motivation, préparation aux entretiens"),
    ("fr_autisme", "Autisme : accompagnement des familles", "Écoute, orientation et soutien aux familles"),
    ("fr_sante", "Santé et prévention", "Information sur le dépistage, la vaccination et l'hygiène de vie"),
    ("fr_couture", "Couture : formation et insertion", "Ateliers d'apprentissage et projet professionnel"),
    ("fr_proprete", "Propreté du quartier", "Sensibilisation, nettoyage et tri des déchets"),
]
VISUELS_INT = [
    ("int_education", "Éducation et alphabétisation", "Femmes, filles et jeunes"),
    ("int_sante", "Santé et prévention", "Santé maternelle et infantile, nutrition, sensibilisation"),
    ("int_eau", "Eau, hygiène et assainissement", "Accès à l'eau potable, hygiène, latrines"),
    ("int_agriculture", "Agriculture et élevage", "Sécurité alimentaire et résilience climatique"),
    ("int_peche", "Pêche et économie bleue", "Formation, équipements et valorisation"),
    ("int_entrepreneuriat", "Entrepreneuriat et coopératives", "Activités génératrices de revenus"),
    ("int_formation", "Formation et emploi des jeunes", "Formation professionnelle et insertion"),
    ("int_humanitaire", "Aide humanitaire d'urgence", "Soutien aux populations touchées par une crise"),
    ("int_handicap", "Handicap et protection", "Inclusion et accès aux services"),
    ("int_environnement", "Environnement et climat", "Reboisement et gestion des ressources"),
]
PROGRAM_LOGOS = {"amira-hope": ("amira-hope.png", "Logo du programme AMIRA HOPE : l'espoir pour chaque enfant"), "maila": ("maila-hope.svg", "MAILA HOPE")}


# Carte des implantations : positions calculées sur les fonds de carte (Natural Earth, domaine public).
# « vue » : carte générale (1000 × 1028) ; « corne » : zoom Corne de l'Afrique (1000 × 695).
CARTE_VILLES = {
    "Rennes": ("vue", 151.8, 189.2),
    "Borama": ("corne", 335.1, 329.3),
    "Laascaanood": ("corne", 774.7, 485.0),
    "Djibouti": ("corne", 331.1, 152.2),
    "Jijiga": ("corne", 294.4, 391.9),
    "Dire Dawa": ("corne", 196.4, 366.0),
}
