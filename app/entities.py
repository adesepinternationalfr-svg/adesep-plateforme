"""Modules de gestion de l'administration.

Chaque module est décrit une seule fois ici ; la table, les écrans, l'export CSV/Excel,
l'import CSV et l'API sont générés à partir de cette description.
"""
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import Boolean, Date, DateTime, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base
from .models import now


@dataclass
class F:
    name: str
    label: str
    type: str = "str"  # str | text | int | money | date | choice | email | bool
    options: list[str] = field(default_factory=list)
    required: bool = False
    in_list: bool = False
    auto: bool = False  # calculé par l'application, non saisissable
    hidden: bool = False  # jamais affiché


@dataclass
class Entity:
    key: str
    label: str
    fields: list[F]
    sensitive: bool = False  # données personnelles renforcées (bénéficiaires…)
    scoped_by_antenna: bool = False  # un responsable d'antenne ne voit que la sienne
    note: str = ""


STATUT = ["en préparation", "actif", "suspendu", "terminé"]
PAYS = "Pays"

ENTITIES: list[Entity] = [
    Entity("membres", "Membres", [
        F("nom", "Nom", required=True, in_list=True), F("prenom", "Prénom", required=True, in_list=True),
        F("email", "E-mail", "email", in_list=True), F("telephone", "Téléphone"),
        F("pays", PAYS, in_list=True), F("ville", "Ville"),
        F("type_adhesion", "Type d'adhésion", "choice", ["membre actif", "membre bienfaiteur", "membre d'honneur", "À CONFIRMER selon statuts"], in_list=True),
        F("cotisation_payee", "Cotisation à jour", "bool", in_list=True), F("date_adhesion", "Date d'adhésion", "date"),
        F("statut", "Statut", "choice", ["en attente de validation", "validé", "refusé", "radié"], in_list=True),
        F("numero_adherent", "N° d'adhérent (attribué à la validation)", auto=True, in_list=True),
        F("valide_jusqu", "Adhésion valide jusqu'au", "date", auto=True, in_list=True),
        F("carte_token", "Jeton de carte", auto=True, hidden=True),
        F("notes", "Notes", "text")]),
    Entity("benevoles", "Bénévoles", [
        F("nom", "Nom", required=True, in_list=True), F("prenom", "Prénom", in_list=True), F("email", "E-mail", "email", in_list=True),
        F("competences", "Compétences", "text"), F("langues", "Langues", in_list=True), F("disponibilites", "Disponibilités"),
        F("zone", "Zone géographique", in_list=True), F("antenne_id", "Antenne (n°)", "int"),
        F("statut", "Statut", "choice", ["candidat", "actif", "inactif"], in_list=True)], scoped_by_antenna=True),
    Entity("beneficiaires", "Bénéficiaires", [
        F("code", "Code dossier (pas de nom complet public)", required=True, in_list=True),
        F("pays", PAYS, in_list=True), F("ville", "Ville"), F("programme", "Programme", in_list=True),
        F("type_accompagnement", "Type d'accompagnement", "choice", ["mère et enfant", "handicap", "aide alimentaire", "éducation", "insertion", "autre"], in_list=True),
        F("antenne_id", "Antenne (n°)", "int"), F("referent", "Référent"),
        F("consentement", "Consentement écrit recueilli", "bool", in_list=True),
        F("statut", "Statut", "choice", ["pré-orientation", "suivi", "clos"], in_list=True),
        F("notes_sociales", "Notes sociales (aucune donnée médicale)", "text")],
        sensitive=True, scoped_by_antenna=True,
        note="Aucune donnée médicale ici : le dossier médical sécurisé n'est pas activé (hébergement HDS à valider)."),
    Entity("partenaires", "Partenaires", [
        F("organisation", "Organisation", required=True, in_list=True), F("pays", PAYS, in_list=True),
        F("type", "Type", "choice", ["fondation", "ONG", "institution", "ambassade", "hôpital", "université", "entreprise", "bailleur"], in_list=True),
        F("contact", "Contact"), F("email", "E-mail", "email"), F("site", "Site internet"),
        F("statut", "Statut", "choice", ["piste", "en discussion", "convention signée", "terminé"], in_list=True),
        F("notes", "Notes", "text"),
        F("verif_existence", "Existence légale vérifiée (statuts, registre)", "bool"),
        F("verif_comptes", "Derniers comptes ou rapport consultés", "bool"),
        F("verif_sanctions", "Listes de sanctions (UE, ONU, France) consultées", "bool"),
        F("niveau_risque", "Niveau de risque", "choice", ["faible", "moyen", "élevé"], in_list=True),
        F("date_verification", "Date de vérification", "date"),
        F("convention_ref", "Référence de la convention signée")],
        note="Un partenaire n'est affiché publiquement qu'avec une convention signée. Avant toute convention : existence légale, comptes et listes de sanctions vérifiés."),
    Entity("donateurs", "Donateurs", [
        F("nom", "Nom ou organisation", required=True, in_list=True), F("email", "E-mail", "email", in_list=True),
        F("type", "Type", "choice", ["particulier", "entreprise", "fondation"], in_list=True),
        F("total_dons", "Total des dons (€)", "money", in_list=True), F("dernier_don", "Dernier don", "date"),
        F("recu_fiscal", "Reçu fiscal émis", "bool"), F("notes", "Notes", "text")], sensitive=True),
    Entity("projets", "Projets et programmes", [
        F("titre", "Titre", required=True, in_list=True),
        F("programme", "Programme", "choice", ["AMIRA HOPE", "MAILA", "Centre enfants handicapés Borama", "Mère, Enfant et Handicap", "WAXAAN", "autre"], in_list=True),
        F("pole", "Pôle", "choice", ["1 Santé et handicap", "2 Solidarité humanitaire", "3 Éducation et formation", "4 Emploi et entrepreneuriat", "5 Environnement", "6 Eau et agriculture", "7 Culture, sport et inclusion", "8 Coopération internationale", "9 Recherche et innovation"], in_list=True),
        F("pays", PAYS, in_list=True), F("antenne_id", "Antenne (n°)", "int"), F("responsable", "Responsable"),
        F("budget_previsionnel", "Budget prévisionnel (€)", "money", in_list=True), F("depenses", "Dépenses engagées (€)", "money"),
        F("date_debut", "Début", "date"), F("date_fin", "Fin", "date"),
        F("statut", "Statut", "choice", STATUT, in_list=True), F("public", "Afficher sur le site", "bool"),
        F("description", "Description", "text")], scoped_by_antenna=True),
    Entity("taches", "Tâches", [
        F("titre", "Tâche", required=True, in_list=True), F("projet_id", "Projet (n°)", "int"),
        F("assigne_a", "Assignée à (e-mail)", "email", in_list=True), F("echeance", "Échéance", "date", in_list=True),
        F("priorite", "Priorité", "choice", ["basse", "normale", "haute", "urgente"], in_list=True),
        F("statut", "Statut", "choice", ["à faire", "en cours", "terminée"], in_list=True), F("details", "Détails", "text")]),
    Entity("antennes", "Antennes", [
        F("nom", "Nom", required=True, in_list=True), F("pays", PAYS, required=True, in_list=True), F("ville", "Ville", in_list=True),
        F("statut", "Statut", "choice", ["opérationnelle", "en préparation", "projet d'implantation"], required=True, in_list=True),
        F("enregistrement_legal", "Enregistrement légal justifié", "bool", in_list=True),
        F("justificatif", "Référence du justificatif"), F("responsable", "Responsable"),
        F("budget_annuel", "Budget annuel (€)", "money"), F("beneficiaires_suivis", "Bénéficiaires suivis", "int"),
        F("description", "Description publique", "text")],
        note="Une antenne n'est présentée comme enregistrée que si un justificatif est référencé."),
    Entity("subventions", "Appels à projets et subventions", [
        F("intitule", "Intitulé", required=True, in_list=True), F("financeur", "Financeur", in_list=True),
        F("montant_max", "Montant maximum (€)", "money"), F("montant_demande", "Montant demandé (€)", "money", in_list=True),
        F("date_limite", "Date limite", "date", in_list=True), F("eligibilite", "Critères d'éligibilité", "text"),
        F("responsable", "Responsable"), F("projet_id", "Projet (n°)", "int"),
        F("statut", "Statut", "choice", ["repéré", "éligibilité à vérifier", "en rédaction", "déposé", "accordé", "refusé", "convention signée", "rapport dû"], in_list=True),
        F("lien", "Lien de l'appel"),
        F("source", "Source de l'information (site officiel, newsletter, contact…)"),
        F("date_verification", "Vérifié sur la source officielle le", "date", in_list=True),
        F("thematique", "Thématique / pôle")],
        note="Veille : chaque appel doit être vérifié sur la source officielle ; il est signalé à revérifier après 30 jours. Les doublons (même lien, ou même intitulé chez le même financeur) sont refusés."),
    Entity("financeurs", "Base des financeurs", [
        F("nom", "Nom", required=True, in_list=True),
        F("type", "Type", "choice", ["fondation", "ONG", "institution", "ambassade", "hôpital", "université", "bailleur international"], in_list=True),
        F("pays", PAYS, in_list=True), F("thematiques", "Thématiques"), F("site", "Site"), F("contact", "Contact"), F("notes", "Notes", "text")]),
    Entity("campagnes", "Campagnes", [
        F("titre", "Titre", required=True, in_list=True), F("programme", "Programme", in_list=True),
        F("objectif_eur", "Objectif (€)", "money", in_list=True), F("collecte_eur", "Collecté (€)", "money", in_list=True),
        F("date_debut", "Début", "date"), F("date_fin", "Fin", "date"),
        F("statut", "Statut", "choice", ["préparation", "en cours", "terminée"], in_list=True), F("public", "Afficher sur le site", "bool")]),
    Entity("stocks", "Stocks et matériel (dont médical)", [
        F("article", "Article", required=True, in_list=True),
        F("categorie", "Catégorie", "choice", ["fauteuil roulant", "lit médicalisé", "rééducation", "équipement hospitalier", "scolaire", "informatique", "vêtements", "fournitures humanitaires"], in_list=True),
        F("quantite", "Quantité", "int", in_list=True), F("etat", "État", "choice", ["neuf", "bon", "à réparer", "hors service"], in_list=True),
        F("entrepot", "Entrepôt", in_list=True), F("donateur", "Donateur"), F("date_entree", "Date d'entrée", "date"),
        F("statut", "Statut", "choice", ["à collecter", "en stock", "réservé", "expédié", "distribué"], in_list=True)]),
    Entity("collectes", "Collectes d'invendus et économie circulaire", [
        F("donateur", "Commerce ou entreprise donatrice", required=True, in_list=True),
        F("type", "Type", "choice", ["alimentaire", "hygiène", "textile", "matériel", "informatique", "mobilier", "autre"], required=True, in_list=True),
        F("description", "Description", "text"),
        F("quantite", "Quantité", "int", in_list=True), F("unite", "Unité", "choice", ["kg", "pièces", "cartons", "palettes", "litres"]),
        F("date_collecte", "Date de collecte", "date", in_list=True),
        F("date_limite", "Date limite (produits alimentaires)", "date", in_list=True),
        F("type_date", "Type de date", "choice", ["DLC (à consommer jusqu'au)", "DDM (de préférence avant)"]),
        F("chaine_froid", "Produit frais (chaîne du froid)", "bool"),
        F("statut", "Statut", "choice", ["proposé", "collecté", "trié", "redistribué", "recyclé", "détruit"], required=True, in_list=True),
        F("destination", "Redistribué à (structure, programme)"), F("antenne_id", "Antenne (n°)", "int"),
        F("attestation_don", "Attestation de don remise (référence)"), F("notes", "Notes", "text")],
        scoped_by_antenna=True,
        note="Aucun produit alimentaire dont la date limite de consommation (DLC) est dépassée ne peut être redistribué. Les produits frais exigent le respect de la chaîne du froid."),
    Entity("expeditions", "Logistique et expéditions", [
        F("reference", "Référence", required=True, in_list=True), F("destination", "Destination", in_list=True),
        F("contenu", "Contenu", "text"), F("transporteur", "Transporteur"), F("date_depart", "Départ", "date", in_list=True),
        F("documents_douane", "Documents douaniers prêts", "bool"),
        F("statut", "Statut", "choice", ["préparation", "en transit", "dédouanement", "livré", "distribué"], in_list=True),
        F("justificatif_reception", "Justificatif de réception (référence)"),
        F("mode_transport", "Mode de transport", "choice", ["maritime (conteneur)", "aérien", "routier", "groupage", "bagage accompagné"]),
        F("pays_transit", "Pays de transit"),
        F("nb_colis", "Nombre de colis", "int"), F("poids_kg", "Poids total (kg)", "int"),
        F("valeur_declaree_eur", "Valeur déclarée (€)", "money"),
        F("caractere_humanitaire", "Envoi humanitaire (dons sans valeur commerciale)", "bool"),
        F("liste_colisage", "Liste de colisage (référence du document)"),
        F("facture_proforma", "Facture pro forma / attestation de don (référence)"),
        F("certificat_don", "Lettre du destinataire / attestation d'exonération (référence)"),
        F("declaration_export", "N° de déclaration d'export (MRN)"),
        F("destinataire", "Destinataire (organisme)"),
        F("date_arrivee", "Arrivée", "date"),
        F("cout_transport_eur", "Coût du transport (€)", "money"), F("cout_douane_eur", "Droits et frais de douane (€)", "money"),
        F("notes_douane", "Notes douane", "text")],
        note="Un envoi ne peut partir (« en transit ») qu'avec les documents douaniers prêts et leur référence. Les règles douanières du pays de destination sont à vérifier pour chaque envoi."),
    Entity("obligations", "Calendrier des obligations", [
        F("intitule", "Obligation", required=True, in_list=True),
        F("categorie", "Catégorie", "choice", ["statutaire", "légale", "fiscale et sociale", "financeur", "antenne", "assurance", "autre"], in_list=True),
        F("fondement", "Fondement (article, texte, convention)"),
        F("concerne", "Concerne", "choice", ["siège", "antenne"], in_list=True), F("antenne_id", "Antenne (n°)", "int"),
        F("echeance", "Échéance", "date", in_list=True),
        F("periodicite", "Périodicité", "choice", ["ponctuelle", "mensuelle", "trimestrielle", "annuelle", "à chaque événement"], in_list=True),
        F("responsable", "Responsable", in_list=True),
        F("statut", "Statut", "choice", ["à faire", "en cours", "fait", "sans objet"], in_list=True),
        F("preuve", "Preuve (référence du document)"), F("notes", "Notes", "text")],
        scoped_by_antenna=True,
        note="Aucune échéance n'est pré-remplie : chaque obligation et sa date doivent être vérifiées (statuts, loi, conventions)."),
    Entity("personnel", "Ressources humaines", [
        F("nom", "Nom", required=True, in_list=True), F("prenom", "Prénom", in_list=True),
        F("statut_rh", "Statut", "choice", ["salarié", "volontaire", "service civique", "stagiaire", "prestataire", "mise à disposition"], required=True, in_list=True),
        F("poste", "Poste ou mission", in_list=True), F("antenne_id", "Antenne (n°)", "int"),
        F("contrat", "Contrat ou convention", "choice", ["CDI", "CDD", "convention de stage", "contrat de service civique", "contrat de prestation", "contrat local (pays d'intervention)", "autre"]),
        F("temps_travail", "Temps de travail"),
        F("date_debut", "Début", "date", in_list=True), F("date_fin", "Fin prévue", "date", in_list=True),
        F("documents", "Pièces (référence du dossier, jamais le document lui-même)"),
        F("etat", "État", "choice", ["en recrutement", "en poste", "terminé"], in_list=True), F("notes", "Notes", "text")],
        sensitive=True, scoped_by_antenna=True,
        note="Données personnelles des intervenants : accès réservé. Ne pas saisir de numéro de sécurité sociale, de pièce d'identité ni de données de santé."),
    Entity("documents", "Documents", [
        F("titre", "Titre", required=True, in_list=True),
        F("type", "Type", "choice", ["statuts", "règlement intérieur", "procès-verbal", "convention", "rapport", "budget", "autre"], in_list=True),
        F("date_document", "Date", "date", in_list=True), F("emplacement", "Emplacement (lien Drive, etc.)"),
        F("public", "Publiable", "bool", in_list=True)], note="Les fichiers restent dans votre stockage (Drive…) : ce module en garde la référence."),
    Entity("finances", "Opérations financières", [
        F("date_operation", "Date", "date", required=True, in_list=True), F("libelle", "Libellé", required=True, in_list=True),
        F("sens", "Sens", "choice", ["recette", "dépense"], required=True, in_list=True),
        F("devise", "Devise", "choice", ["EUR", "USD", "ETB", "DJF", "SOS", "SLSH", "GBP", "SAR", "AED"], required=True, in_list=True),
        F("montant_devise", "Montant dans la devise", "money", required=True, in_list=True),
        F("taux_change", "Taux de change (1 unité = x €) — 1 pour l'euro", "rate", required=True),
        F("date_change", "Date du taux de change", "date"),
        F("montant", "Montant converti (€)", "money", auto=True, in_list=True),
        F("categorie", "Catégorie", "choice", ["cotisations", "dons", "subventions", "manifestations", "achats", "transport", "salaires", "frais bancaires", "loyer", "autre"], in_list=True),
        F("projet_id", "Projet (n°)", "int"), F("antenne_id", "Antenne (n°)", "int"),
        F("justificatif", "Justificatif (référence de la pièce)"), F("rapprochement", "Rapproché avec le relevé bancaire", "bool"),
        F("statut_validation", "Validation", auto=True, in_list=True), F("valide_par", "Validée par", auto=True)],
        sensitive=True, scoped_by_antenna=True,
        note="Au-delà du seuil de double validation, une opération doit être validée par une autre personne habilitée que celle qui l'a saisie."),
    Entity("indicateurs", "Indicateurs", [
        F("nom", "Indicateur", required=True, in_list=True), F("projet_id", "Projet (n°)", "int"), F("antenne_id", "Antenne (n°)", "int"),
        F("periode", "Période", in_list=True), F("cible", "Cible", "int", in_list=True), F("realise", "Réalisé", "int", in_list=True),
        F("source", "Source de la donnée")], scoped_by_antenna=True),
    Entity("communications", "Communications", [
        F("titre", "Titre", required=True, in_list=True), F("canal", "Canal", "choice", ["site", "newsletter", "réseaux sociaux", "presse"], in_list=True),
        F("date_prevue", "Date prévue", "date", in_list=True), F("statut", "Statut", "choice", ["idée", "rédaction", "validation", "publié"], in_list=True),
        F("contenu", "Contenu", "text")]),
    Entity("evenements", "Événements", [
        F("titre", "Titre", required=True, in_list=True), F("date_evenement", "Date", "date", in_list=True), F("lieu", "Lieu", in_list=True),
        F("places", "Places", "int"), F("public", "Afficher sur le site", "bool", in_list=True), F("description", "Description", "text")]),
    Entity("dossiers", "Dossiers humanitaires", [
        F("numero", "N° de dossier", auto=True, in_list=True),
        F("beneficiaire_code", "Code bénéficiaire (jamais de nom complet)", required=True, in_list=True),
        F("public", "Public", "choice", ["enfant", "adulte", "personne handicapée", "réfugié(e)", "famille"], required=True, in_list=True),
        F("programme", "Programme", "choice", ["Mère, Enfant et Handicap", "AMIRA HOPE", "MAILA", "aide alimentaire", "autre"], in_list=True),
        F("gestionnaire", "Gestionnaire du dossier (e-mail)", "email", required=True, in_list=True),
        F("pays", PAYS, in_list=True), F("antenne_id", "Antenne (n°)", "int"),
        F("etape", "Étape", "choice", ["1 réception", "2 évaluation des besoins", "3 recherche de solutions", "4 décision", "5 mise en œuvre", "6 suivi", "7 clôturé", "8 archivé"], required=True, in_list=True),
        F("priorite", "Priorité", "choice", ["basse", "normale", "haute", "urgente"], in_list=True),
        F("criteres_vulnerabilite", "Critères de vulnérabilité (sans donnée médicale)", "text"),
        F("besoins", "Évaluation des besoins (sans donnée médicale)", "text"),
        F("autorisation_parentale", "Autorisation parentale écrite recueillie (mineur)", "bool"),
        F("autorisation_ref", "Référence de l'autorisation (lieu de classement)"),
        F("solutions", "Solutions recherchées / partenaires sollicités", "text"),
        F("budget_individuel", "Budget individuel (€)", "money"), F("financement", "Financements recherchés ou obtenus", "text"),
        F("decision", "Décision (qui, quand, quoi)", "text"),
        F("resultats", "Évaluation des résultats", "text"), F("date_cloture", "Date de clôture", "date")],
        sensitive=True, scoped_by_antenna=True,
        note="Aucune donnée médicale : diagnostics, traitements et documents médicaux sont interdits tant que l'hébergement certifié HDS n'est pas en place. Un dossier ne peut être clôturé sans évaluation des résultats."),
    Entity("risques", "Registre des risques", [
        F("titre", "Risque", required=True, in_list=True),
        F("categorie", "Catégorie", "choice", ["protection de l'enfance", "abus et exploitation", "fraude", "corruption", "conflit d'intérêts", "sécurité des équipes", "données personnelles", "financier", "réputation"], required=True, in_list=True),
        F("probabilite", "Probabilité (1 à 5)", "int", required=True, in_list=True), F("gravite", "Gravité (1 à 5)", "int", required=True, in_list=True),
        F("criticite", "Criticité (probabilité × gravité)", "int", auto=True, in_list=True),
        F("mesures", "Mesures de prévention", "text"), F("responsable", "Responsable"),
        F("revue", "Prochaine revue", "date", in_list=True), F("statut", "Statut", "choice", ["ouvert", "maîtrisé", "clos"], in_list=True)], sensitive=True),
    Entity("incidents", "Incidents et plaintes", [
        F("date_incident", "Date", "date", required=True, in_list=True),
        F("type", "Type", "choice", ["protection de l'enfance", "abus ou exploitation", "fraude", "corruption", "sécurité", "violation de données", "plainte d'un bénéficiaire", "autre"], required=True, in_list=True),
        F("signalement_ref", "Référence du signalement (ADS-SIG-…)", in_list=True),
        F("description", "Description factuelle", "text", required=True),
        F("mesures_immediates", "Mesures immédiates", "text"), F("enquete", "Traitement indépendant : qui instruit", "text"),
        F("autorites", "Autorités informées (le cas échéant)", "text"), F("decision", "Décision et suites", "text"),
        F("statut", "Statut", "choice", ["reçu", "en instruction", "clos"], in_list=True)], sensitive=True,
        note="Traitement confidentiel. La personne mise en cause ne peut ni instruire ni consulter le dossier."),
    Entity("conflits", "Déclarations de conflits d'intérêts", [
        F("personne", "Personne déclarante", required=True, in_list=True), F("fonction", "Fonction", in_list=True),
        F("date_declaration", "Date", "date", required=True, in_list=True), F("nature", "Nature de l'intérêt", "text", required=True),
        F("mesure", "Mesure décidée (déport, information du CA…)", "text"), F("valide_par", "Examiné par", in_list=True)], sensitive=True)
]

ENTITY_BY_KEY = {e.key: e for e in ENTITIES}
MODELS: dict[str, type] = {}

_COL = {
    "str": lambda: mapped_column(String(255), default=""),
    "email": lambda: mapped_column(String(255), default=""),
    "choice": lambda: mapped_column(String(120), default=""),
    "text": lambda: mapped_column(Text, default=""),
    "int": lambda: mapped_column(Integer, nullable=True),
    "money": lambda: mapped_column(Numeric(12, 2), nullable=True),
    "rate": lambda: mapped_column(Numeric(18, 8), nullable=True),
    "date": lambda: mapped_column(Date, nullable=True),
    "bool": lambda: mapped_column(Boolean, default=False),
}
_PY = {"rate": float, "str": str, "email": str, "choice": str, "text": str, "int": int, "money": float, "date": date, "bool": bool}

for _e in ENTITIES:
    ns = {
        "__tablename__": f"e_{_e.key}",
        "__annotations__": {"id": Mapped[int], "created_at": Mapped[object], "updated_at": Mapped[object], "created_by": Mapped[str]},
        "id": mapped_column(primary_key=True),
        "created_at": mapped_column(DateTime, default=now),
        "updated_at": mapped_column(DateTime, default=now, onupdate=now),
        "created_by": mapped_column(String(255), default=""),
    }
    for _f in _e.fields:
        ns["__annotations__"][_f.name] = Mapped[object]
        ns[_f.name] = _COL[_f.type]()
    MODELS[_e.key] = type(f"E_{_e.key}", (Base,), ns)
