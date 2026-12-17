"""Génère la migration 0004 (modèles de formulaires) à partir des définitions ci-dessous.
Les libellés somaliens des formulaires LAS proviennent du Kit_12_formulaires du Drive ;
les autres modèles n'ont pas encore de traduction somalie (affichée « à traduire »)."""
import json, pathlib

def f(key, fr, so=None, en=None, type="text", required=False, options=None):
    d = {"key": key, "label": {"fr": fr, **({"so": so} if so else {}), **({"en": en} if en else {})}, "type": type}
    if required: d["required"] = True
    if options: d["options"] = [{"value": v, "label": {"fr": a, **({"so": b} if b else {})}} for v, a, b in options]
    return d

def s(fr, fields, so=None, en=None):
    return {"title": {"fr": fr, **({"so": so} if so else {}), **({"en": en} if en else {})}, "fields": fields}

YN = [("oui","Oui","Haa"),("non","Non","Maya")]
YNA = [("oui","Oui","Haa"),("non","Non","Maya"),("aide","Avec aide","Caawimo")]

T = []
T.append(dict(code="LAS-MEH-01", category="Recensement et protection", dep="D10", conf="confidentiel",
  title_fr="Fiche d'enregistrement de la famille — Mère, Enfant et Handicap (Laascaanood)",
  title_so="Foomka diiwaangelinta qoyska — Hooyada, Ilmaha iyo Naafonimada (Laascaanood)",
  title_en="Family registration form — Mother, Child and Disability (Laascaanood)",
  retention="Durée du programme + 5 ans, puis anonymisation",
  source="Drive : Kit_12_formulaires.pdf / LAS-01 à LAS-12 (version somalie). Rubriques médicales (diagnostic, médecin, traitements, déglutition, régime médical, rapport médical) retirées tant que l'hébergement HDS n'est pas validé.",
  schema=dict(intro={"fr":"Un formulaire par enfant. Données confidentielles. Si vous ne connaissez pas la réponse, écrivez « Je ne sais pas ».","so":"Foom gaar ah u buuxi ilmo kasta. Xogtu waa sir. Haddii aadan garanayn jawaab, qor “Ma garanayo”."},
  sections=[
   s("1. Identité de l'enfant et de la famille",[
     f("child_name","Nom de l'enfant","Magaca ilmaha",required=True),
     f("birth","Date de naissance / âge","Taariikhda dhalashada / da’da"),
     f("mother_name","Nom de la mère ou du responsable","Magaca hooyada ama masuulka",required=True),
     f("father_name","Nom du père","Magaca aabbaha"),
     f("locality","Quartier / lieu de résidence (pas d'adresse précise)","Xaafadda / goobta deggenaanshaha"),
     f("phone","Téléphone","Telefoonka"),
     f("children_count","Nombre d'enfants au foyer","Tirada carruurta guriga",type="number"),
     f("dependents","Nombre de personnes à charge","Tirada dadka ku tiirsan qoyska",type="number")],"Aqoonsiga ilmaha iyo qoyska"),
   s("2. Situation familiale",[
     f("single_mother","La mère est-elle seule responsable des enfants ?","Hooyadu keligeed ma masuul ka tahay carruurta?",type="radio",options=YN),
     f("occupation","Activité du parent / responsable","Shaqada waalidka / masuulka"),
     f("income","Revenu mensuel du foyer et devise","Dakhliga qoyska bishii iyo lacagta lagu cabbiray"),
     f("other_aid","Autres aides reçues par la famille","Caawimo kale oo qoysku helo"),
     f("priority","Priorité urgente","Mudnaanta degdegga ah",type="textarea")],"Xaaladda qoyska"),
   s("3. Autonomie de l'enfant (informations fonctionnelles uniquement)",[
     f("walk","L'enfant peut-il marcher seul ?","Ilmuhu kaligiis ma socon karaa?",type="radio",options=YNA),
     f("eat","L'enfant peut-il manger seul ?","Ilmuhu kaligiis ma cuni karaa?",type="radio",options=YNA)],"Xaaladda ilmaha"),
   s("4. Couches et hygiène",[
     f("diaper_size","Poids de l'enfant / taille de couche","Miisaanka ilmaha / cabbirka xafaayadda"),
     f("diapers_per_day","Nombre de couches par jour","Tirada xafaayadaha maalintii",type="number"),
     f("diapers_per_pack","Nombre de couches par paquet","Tirada xafaayadaha baakadka ku jira",type="number"),
     f("pack_price","Prix du paquet et devise","Qiimaha baakadka iyo nooca lacagta"),
     f("hygiene","Savon, lingettes, crème ou autres produits","Saabuun, masaxado, kareem ama alaab kale")],"Xafaayadaha iyo nadaafadda"),
   s("5. Alimentation et nutrition",[
     f("usual_food","Alimentation habituelle de l'enfant","Cuntada uu ilmuhu caadi ahaan cuno"),
     f("meals_per_day","Nombre de repas par jour","Tirada jeer ee uu wax cuno maalintii",type="number"),
     f("missing_food","Aliments qui manquent à la famille","Cuntooyinka qoyska ka maqan"),
     f("food_cost","Coût mensuel de l'alimentation et devise","Qiimaha cuntada bishii iyo nooca lacagta")],"Cunto iyo nafaqo"),
   s("6. Documents (si disponibles)",[
     f("doc_birth","Justificatif de naissance de l'enfant","Caddeynta dhalashada ilmaha",type="checkbox"),
     f("doc_parent_id","Pièce d'identité du parent / responsable","Aqoonsiga waalidka/masuulka",type="checkbox"),
     f("doc_residence","Justificatif de résidence","Caddeyn deggenaansho",type="checkbox"),
     f("doc_prices","Relevé des prix locaux (couches, alimentation)","Qiimaha xafaayadaha iyo cuntada ee suuqa deegaanka",type="checkbox")],"Dukumentiyada la codsanayo"),
   s("7. Consentement du parent / représentant légal",[
     f("consent_collect","J'accepte que l'association collecte et utilise les données nécessaires à l'évaluation des besoins, à la recherche d'aides et à la gestion des distributions.","Waxaan oggolahay in ADESEP INTERNATIONAL ay ururiso oo isticmaasho xogta lagama maarmaanka u ah qiimeynta baahida, raadinta deeqaha iyo maamulka qaybinta.",type="radio",options=YN,required=True),
     f("consent_share","J'accepte le partage des seules données nécessaires avec des organismes d'aide vérifiés, de façon sécurisée.","Waxaan oggolahay in xogta lagama maarmaanka ah lala wadaago oo keliya hay’adaha caawimada ee la xaqiijiyey, si ammaan ah.",type="radio",options=YN),
     f("guardian","Nom et lien du responsable","Magaca iyo xiriirka masuulka",required=True),
     f("place_date","Lieu et date","Goobta iyo taariikhda",required=True)],"Oggolaanshaha waalidka / masuulka sharciga ah")],
  notice={"fr":"Le consentement est facultatif et ne garantit aucune aide. Droits d'accès, de rectification, d'effacement et de retrait : adesepinternational.fr@gmail.com. Aucune photo ou donnée identifiante n'est publiée sans consentement spécifique.",
          "so":"Oggolaanshahani waa ikhtiyaari, mana dammaanad qaadayo deeq ama lacag. Waxaan codsan karaa helitaanka, sixidda ama tirtiridda xogta, ama ka noqon karaa oggolaanshaha anigoo la xiriiraya adesepinternational.fr@gmail.com."},
  signatures=[{"fr":"Signature du parent / responsable","so":"Saxiixa waalidka / masuulka"},{"fr":"Signature du second parent (si nécessaire)","so":"Saxiixa waalidka labaad (haddii loo baahdo)"},{"fr":"Nom et signature de l'enquêteur","so":"Magaca iyo saxiixa qofka foomka qaaday"}])))

T.append(dict(code="LAS-MEH-02", category="Recensement et protection", dep="D14", conf="interne",
  title_fr="Budget mensuel et suivi des distributions — Mère, Enfant et Handicap",
  title_so="Miisaaniyadda iyo dabagalka bil kasta", title_en="Monthly budget and distribution follow-up",
  retention="10 ans (pièce justificative)", source="Drive : Kit_12_formulaires.pdf, page 4",
  schema=dict(intro={"fr":"Rempli par le responsable du programme. Indiquer clairement la devise (monnaie locale ou USD).","so":"Qaybtan waxaa buuxinaya masuulka barnaamijka. Qiimaha ku qor lacagta deegaanka ama USD, adigoo si cad u sheegaya nooca lacagta."},
  sections=[s("Besoins du mois",[
     f("family_ref","Référence de la famille","Lambarka faylka",required=True),
     f("month","Mois concerné",type="text",required=True),
     f("currency","Devise",type="select",options=[("USD","USD",None),("SLSH","Shilling du Somaliland",None),("SOS","Shilling somalien",None),("ETB","Birr",None)],required=True),
     f("diapers_qty","Couches — quantité","Xafaayado",type="number"), f("diapers_unit","Couches — prix unitaire",type="number"),
     f("food_qty","Alimentation / nutrition — quantité","Cunto / nafaqo",type="number"), f("food_unit","Alimentation — prix unitaire",type="number"),
     f("hygiene_qty","Produits d'hygiène — quantité","Agabka nadaafadda",type="number"), f("hygiene_unit","Hygiène — prix unitaire",type="number"),
     f("transport","Transport / distribution — montant","Gaadiid / qaybinta",type="number")],"Baahida"),
   s("Suivi de la distribution",[
     f("dist_date","Date de distribution",type="date"),
     f("dist_received","Articles reçus",type="textarea"),
     f("dist_notes","Observations",type="textarea")],"Dabagalka qaybinta")],
  signatures=[{"fr":"Signature du bénéficiaire / responsable"},{"fr":"Signature du responsable du programme"}])))

def simple(code, cat, dep, conf, title, title_en, sections, sigs, retention):
    T.append(dict(code=code, category=cat, dep=dep, conf=conf, title_fr=title, title_en=title_en, title_so=None,
                  retention=retention, source="Modèle AIMS v1 — traduction somalie à faire",
                  schema=dict(sections=sections, signatures=[{"fr":x} for x in sigs])))

simple("ADM-01","Administration des antennes","D04","interne","Fiche de création d'une antenne","Branch creation form",[
  s("Identification",[f("name","Nom proposé",required=True),f("city","Ville",required=True),f("country","Pays",required=True),
    f("status","Statut demandé",type="select",options=[("projet","Projet d'implantation",None),("en_preparation","En préparation",None)],required=True)]),
  s("Justification",[f("needs","Besoins identifiés",type="textarea",required=True),f("statutes","Article des statuts invoqué",required=True),
    f("manager","Responsable pressenti"),f("legal","Démarches d'enregistrement locales envisagées",type="textarea")])],
  ["Demandeur","Direction internationale"],"Permanente (gouvernance)")
simple("RH-01","Ressources humaines","D05","confidentiel","Fiche d'engagement bénévole","Volunteer commitment form",[
  s("Identité",[f("name","Nom et prénom",required=True),f("email","Email",type="email"),f("phone","Téléphone"),f("branch_pref","Antenne souhaitée")]),
  s("Engagement",[f("skills","Compétences",type="textarea"),f("availability","Disponibilités"),
    f("code","J'ai lu et j'accepte le code de conduite et la politique de protection de l'enfance",type="checkbox",required=True)])],
  ["Bénévole","Responsable d'antenne"],"Durée de l'engagement + 2 ans")
simple("FIN-01","Finances et comptabilité","D06","interne","Demande d'avance ou de remboursement de frais","Advance or expense claim",[
  s("Demande",[f("kind","Type",type="select",options=[("avance","Avance",None),("remboursement","Remboursement",None)],required=True),
    f("purpose","Objet",required=True),f("amount","Montant",type="number",required=True),f("currency","Devise",required=True),
    f("project","Projet / ligne budgétaire"),f("receipts","Nombre de justificatifs joints",type="number")])],
  ["Demandeur","Validation (personne différente du demandeur)","Comptable"],"10 ans")
simple("LOG-01","Achats et logistique","D19","interne","Bon de réception de marchandises","Goods received note",[
  s("Réception",[f("po","Référence du bon de commande",required=True),f("supplier","Fournisseur",required=True),f("date","Date de réception",type="date",required=True),
    f("items","Articles reçus (désignation, quantité, lot, péremption)",type="textarea",required=True),f("issues","Anomalies constatées",type="textarea")])],
  ["Réceptionnaire","Responsable logistique"],"10 ans")
simple("GOV-01","Gouvernance et juridique","D02","interne","Procès-verbal de réunion (modèle)","Meeting minutes (template)",[
  s("Réunion",[f("kind","Instance",type="select",options=[("bureau","Bureau",None),("ago","Assemblée générale ordinaire",None),("age","Assemblée générale extraordinaire",None),("antenne","Réunion d'antenne",None)],required=True),
    f("date","Date",type="date",required=True),f("present","Présents",type="textarea"),f("quorum","Quorum atteint ?",type="radio",options=[("oui","Oui",None),("non","Non",None)])]),
  s("Délibérations",[f("agenda","Ordre du jour",type="textarea"),f("decisions","Décisions adoptées (avec résultat des votes)",type="textarea")])],
  ["Président de séance","Secrétaire de séance"],"Permanente")
simple("MEAL-01","Rapports et évaluations","D23","interne","Rapport mensuel d'antenne","Monthly branch report",[
  s("Période",[f("month","Mois",required=True),f("branch","Antenne",required=True)]),
  s("Activités et résultats",[f("activities","Activités réalisées",type="textarea",required=True),f("results","Résultats (chiffres réels uniquement)",type="textarea"),
    f("difficulties","Difficultés et risques",type="textarea"),f("next","Priorités du mois suivant",type="textarea")])],
  ["Responsable d'antenne","Direction internationale"],"5 ans")
simple("PROT-01","Recensement et protection","D12","strict","Signalement d'incident (protection de l'enfance / PSEA)","Incident report (safeguarding / PSEA)",[
  s("Signalement",[f("date","Date des faits",type="date"),f("kind","Nature",type="select",options=[("protection_enfance","Protection de l'enfance",None),("psea","Exploitation / abus sexuels (PSEA)",None),("securite","Sécurité",None),("fraude","Fraude",None),("autre","Autre",None)],required=True),
    f("facts","Description factuelle (sans jugement, sans nom de l'enfant si possible)",type="textarea",required=True),f("immediate","Mesures immédiates prises",type="textarea")])],
  ["Personne qui signale"],"5 ans après clôture")

sql = ["-- AIMS — Migration 0004 : modèles de formulaires (générée par supabase/forms/build_forms.py)"]
for t in T:
    sql.append("insert into form_templates(code,title_fr,title_en,title_so,category,department_id,version,schema,confidentiality,retention,source) select "
      + ",".join([repr_ for repr_ in [
        "'"+t['code']+"'", "$t$"+t['title_fr']+"$t$", "$t$"+(t.get('title_en') or '')+"$t$",
        ("$t$"+t['title_so']+"$t$") if t.get('title_so') else "null", "$t$"+t['category']+"$t$", "d.id", "'1.0'",
        "$j$"+json.dumps(t['schema'], ensure_ascii=False)+"$j$::jsonb", "'"+t['conf']+"'", "$t$"+t['retention']+"$t$", "$t$"+t['source']+"$t$"]])
      + f" from departments d where d.code = '{t['dep']}';")
out = pathlib.Path(__file__).resolve().parents[1] / "migrations" / "0004_form_templates.sql"
out.write_text("\n".join(sql) + "\n", encoding="utf-8")
print(out, len(T))
