"""Définition de tous les formulaires publics.

Chaque formulaire : enregistrement en base, numéro de référence, validation serveur,
anti-spam (champ piège + délai minimal + limite par heure), accusé de réception, suivi admin.
Les libellés sont des clés de traduction (voir app/locales/*.json) ; à défaut le texte français est affiché.
"""
import re
from dataclasses import dataclass, field

EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,190}\.[a-zA-Z]{2,}$")
PHONE_RE = re.compile(r"^[0-9+ ().-]{6,25}$")


@dataclass
class FF:
    name: str
    label: str
    type: str = "text"  # text | email | tel | textarea | select | multi | checkbox | date | number | url
    required: bool = False
    options: list[str] = field(default_factory=list)
    max: int = 500
    help: str = ""


@dataclass
class Form:
    key: str
    title: str
    intro: str
    fields: list[FF]
    code: str  # préfixe de la référence
    confidential: bool = False
    mailbox: str = "contact"
    retention_days: int = 1095  # 3 ans par défaut, ajustable dans la politique de confidentialité
    note: str = ""


IDENT = [FF("nom", "Nom", required=True, max=100), FF("prenom", "Prénom", required=True, max=100),
         FF("email", "E-mail", "email", required=True, max=200), FF("telephone", "Téléphone (facultatif)", "tel", max=25)]
LIEU = [FF("pays", "Pays", required=True, max=80), FF("ville", "Ville", max=80)]
POLES = ["Santé et handicap", "Solidarité humanitaire", "Éducation et formation", "Emploi et entrepreneuriat",
         "Environnement", "Eau, agriculture et sécurité alimentaire", "Culture, sport et inclusion",
         "Coopération internationale", "Recherche et innovation"]

FORMS: list[Form] = [
    Form("adhesion", "Adhérer à ADESEP INTERNATIONAL",
         "Selon l'article 7 des statuts, toute demande d'adhésion est étudiée par le Bureau. Le montant de la cotisation est fixé par l'Assemblée générale.",
         IDENT + LIEU + [
             FF("profession", "Profession", max=120),
             FF("type_adhesion", "Type d'adhésion souhaité", "select", True, ["Membre actif", "Membre bienfaiteur"]),
             FF("competences", "Compétences que vous souhaitez partager", "textarea", max=1500),
             FF("motivation", "Motivation", "textarea", True, max=2000),
             FF("accepte_statuts", "J'ai lu et j'accepte les statuts et le règlement intérieur", "checkbox", True)],
         "ADH", mailbox="contact"),
    Form("benevolat", "Devenir bénévole", "Dites-nous ce que vous savez faire et quand vous êtes disponible.",
         IDENT + LIEU + [
             FF("competences", "Compétences", "textarea", True, max=1500),
             FF("disponibilites", "Disponibilités", required=True, max=300),
             FF("langues", "Langues parlées", required=True, max=200),
             FF("experience", "Expérience associative ou humanitaire", "textarea", max=1500),
             FF("domaines", "Domaines d'intervention", "multi", True, POLES),
             FF("cv_lien", "Lien vers votre CV (facultatif)", "url", max=300,
                help="L'envoi de fichier n'est pas encore activé : indiquez un lien (Drive, LinkedIn…).")],
         "BEN", mailbox="benevolat"),
    Form("aide", "Demander une aide", "Formulaire de pré-orientation réservé aux adultes. N'indiquez aucune information médicale détaillée ni document médical : un membre de l'équipe vous recontactera.",
         IDENT + [
             FF("pays", "Pays de résidence", required=True, max=80), FF("ville", "Ville", max=80),
             FF("nature", "Nature de la demande", "select", True, ["Aide alimentaire", "Accompagnement mère et enfant", "Handicap (orientation)", "Éducation / formation", "Emploi / insertion", "Démarches administratives", "Autre"]),
             FF("situation", "Situation générale (sans détail médical)", "textarea", True, max=2000),
             FF("urgence", "Niveau d'urgence déclaré", "select", True, ["Faible", "Moyen", "Élevé"]),
             FF("majeur", "Je certifie être majeur(e) et faire cette demande pour moi ou pour un enfant dont j'ai la charge", "checkbox", True)],
         "AID", confidential=True, mailbox="humanitaire", retention_days=730,
         note="En cas de danger immédiat, contactez les services d'urgence de votre pays (en France : 112)."),
    Form("partenariat", "Proposer un partenariat", "Fondations, ONG, institutions, entreprises, universités, hôpitaux : présentez votre proposition.",
         [FF("organisation", "Organisation", required=True, max=200), FF("pays", "Pays", required=True, max=80),
          FF("nom", "Nom du responsable", required=True, max=150), FF("fonction", "Fonction", max=120),
          FF("email", "E-mail professionnel", "email", True, max=200), FF("telephone", "Téléphone", "tel", max=25),
          FF("site", "Site internet", "url", max=300), FF("domaine", "Domaine d'activité", required=True, max=200),
          FF("proposition", "Proposition de coopération", "textarea", True, max=3000),
          FF("soutien", "Type de soutien proposé", "multi", True, ["Financier", "Technique", "Matériel", "Expertise", "Mise en réseau", "Autre"])],
         "PAR", mailbox="partenariats"),
    Form("don_materiel", "Donner du matériel", "Fauteuils, lits médicalisés, matériel de rééducation, scolaire ou informatique…",
         IDENT + [
             FF("type_materiel", "Type de matériel", "select", True, ["Fauteuil roulant", "Lit médicalisé", "Matériel de rééducation", "Équipement hospitalier", "Matériel scolaire", "Ordinateurs", "Vêtements", "Autre"]),
             FF("description", "Description", "textarea", True, max=1500), FF("quantite", "Quantité", "number", True, max=6),
             FF("etat", "État", "select", True, ["Neuf", "Bon état", "À réviser"]),
             FF("localisation", "Localisation du matériel (ville, pays)", required=True, max=150),
             FF("recuperation", "Conditions de récupération", "textarea", max=800),
             FF("disponibilite", "Disponible à partir de", "date"),
             FF("photos_lien", "Lien vers des photos (facultatif)", "url", max=300)],
         "MAT", mailbox="dons"),
    Form("don", "Promesse de don", "Les paiements en ligne ne sont pas encore ouverts : cette promesse nous permet de vous recontacter dès que le paiement sécurisé sera activé.",
         IDENT + [
             FF("type_don", "Type de don", "select", True, ["Don ponctuel", "Don mensuel", "Don affecté à un projet", "Don libre", "Don d'entreprise"]),
             FF("montant", "Montant envisagé (€)", "number", max=8),
             FF("projet", "Projet soutenu (facultatif)", "select", options=["", "AMIRA HOPE", "MAILA", "Centre pour enfants handicapés à Borama", "Mère, Enfant et Handicap", "Là où les besoins sont les plus grands"])],
         "DON", mailbox="dons",
         note="Aucun paiement n'est demandé ici. L'éligibilité aux réductions d'impôt n'est pas encore vérifiée : aucun reçu fiscal ne peut être promis."),
    Form("candidature", "Candidature professionnelle", "Postulez à une offre ou envoyez une candidature spontanée.",
         IDENT + LIEU + [FF("poste", "Poste visé", required=True, max=150), FF("message", "Message", "textarea", True, max=3000),
                         FF("cv_lien", "Lien vers votre CV", "url", True, max=300)], "CAN", mailbox="direction"),
    Form("stage", "Demande de stage", "Étudiants et personnes en reconversion.",
         IDENT + [FF("etablissement", "Établissement", required=True, max=200), FF("periode", "Période souhaitée", required=True, max=150),
                  FF("domaine", "Domaine", "select", True, POLES), FF("message", "Message", "textarea", True, max=2000)], "STA", mailbox="direction"),
    Form("evenement", "Inscription à un événement", "",
         IDENT + [FF("evenement", "Événement", required=True, max=200), FF("participants", "Nombre de participants", "number", True, max=3)],
         "EVT", mailbox="contact", retention_days=365),
    Form("documentation", "Demande de documentation", "Plaquette, rapports, statuts…",
         IDENT + [FF("organisation", "Organisation (facultatif)", max=200), FF("document", "Document souhaité", "textarea", True, max=800)], "DOC"),
    Form("newsletter", "Recevoir la lettre d'information", "Une lettre occasionnelle ; désinscription possible à tout moment.",
         [FF("email", "E-mail", "email", True, max=200), FF("langue", "Langue préférée", "select", True, ["Français", "English", "Soomaali", "العربية"])],
         "NEW", retention_days=1095),
    Form("presse", "Contact presse", "",
         IDENT + [FF("media", "Média", required=True, max=200), FF("sujet", "Sujet", required=True, max=200), FF("message", "Message", "textarea", True, max=2000)],
         "PRE", mailbox="presse"),
    Form("projet", "Proposer un projet", "Une idée de projet en lien avec nos missions ?",
         IDENT + LIEU + [FF("titre", "Titre du projet", required=True, max=200), FF("pole", "Pôle", "select", True, POLES),
                         FF("description", "Description", "textarea", True, max=3000), FF("budget", "Budget estimé (€)", "number", max=10)], "PRJ", mailbox="direction"),
    Form("reclamation", "Réclamation", "Un problème avec nos services ? Nous vous répondons.",
         IDENT + [FF("objet", "Objet", required=True, max=200), FF("message", "Description", "textarea", True, max=3000)],
         "REC", confidential=True, mailbox="direction"),
    Form("signalement", "Signalement confidentiel", "Pour signaler un comportement contraire à nos valeurs, une fraude ou un risque pour un enfant. Vous pouvez rester anonyme ; seules les personnes habilitées lisent ces signalements.",
         [FF("anonyme", "Je souhaite rester anonyme", "checkbox"), FF("nom", "Nom (facultatif)", max=100),
          FF("email", "E-mail pour vous répondre (facultatif)", "email", max=200),
          FF("categorie", "Catégorie", "select", True, ["Protection de l'enfance", "Fraude ou détournement", "Harcèlement ou discrimination", "Conflit d'intérêts", "Autre"]),
          FF("faits", "Description des faits", "textarea", True, max=4000), FF("date_faits", "Date des faits (approximative)", max=100)],
         "SIG", confidential=True, mailbox="direction", retention_days=1825,
         note="Si un enfant est en danger immédiat, appelez le 112. En France, le 119 (Allô Enfance en Danger) est joignable 24 h/24."),
    Form("rgpd", "Exercer vos droits sur vos données", "Accès, rectification, effacement, opposition, limitation, portabilité.",
         IDENT + [FF("droit", "Droit exercé", "select", True, ["Accès", "Rectification", "Effacement", "Opposition", "Limitation", "Portabilité"]),
                  FF("reference", "Référence d'une demande précédente (facultatif)", max=40), FF("precision", "Précisions", "textarea", max=2000)],
         "RGP", confidential=True, mailbox="direction", retention_days=1095),
    Form("contact", "Nous contacter", "",
         IDENT + [FF("sujet", "Sujet", required=True, max=200), FF("message", "Message", "textarea", True, max=3000)], "CON"),
]
FORM_BY_KEY = {f.key: f for f in FORMS}


def validate(form: Form, raw: dict) -> tuple[dict, dict]:
    """Retourne (données nettoyées, erreurs par champ)."""
    data, errors = {}, {}
    for f in form.fields:
        if f.type == "multi":
            vals = [v for v in raw.get(f.name + "[]", []) if v in f.options]
            if f.required and not vals:
                errors[f.name] = "Choisissez au moins une option."
            data[f.name] = vals
            continue
        if f.type == "checkbox":
            val = raw.get(f.name) in ("on", "1", "true", "oui")
            if f.required and not val:
                errors[f.name] = "Cette case est obligatoire."
            data[f.name] = val
            continue
        v = (raw.get(f.name) or "").strip()
        if len(v) > f.max:
            errors[f.name] = f"{f.max} caractères maximum."
        elif f.required and not v:
            errors[f.name] = "Champ obligatoire."
        elif v:
            if f.type == "email" and not EMAIL_RE.match(v):
                errors[f.name] = "Adresse e-mail invalide."
            elif f.type == "tel" and not PHONE_RE.match(v):
                errors[f.name] = "Numéro invalide."
            elif f.type == "number" and not re.fullmatch(r"\d+([.,]\d{1,2})?", v):
                errors[f.name] = "Nombre attendu."
            elif f.type == "url" and not re.match(r"^https?://[^\s<>\"']+$", v):
                errors[f.name] = "Lien invalide (doit commencer par http:// ou https://)."
            elif f.type == "date" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
                errors[f.name] = "Date invalide."
            elif f.type == "select" and v not in f.options:
                errors[f.name] = "Choix invalide."
        data[f.name] = v
    return data, errors
