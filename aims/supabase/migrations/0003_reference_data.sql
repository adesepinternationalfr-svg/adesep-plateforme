-- AIMS — Migration 0003 : données de référence (aucune donnée personnelle).

insert into organizations(name, legal_form, legal_status, hq_city, email)
values ('ADESEP INTERNATIONAL', 'Association loi 1901', 'declaration_en_attente', 'Rennes', 'adesepinternational.fr@gmail.com');

insert into countries(code, name_fr, name_en, name_so, currency) values
  ('FR','France','France','Faransiis','EUR'),
  ('SO','Somalie / Somaliland (à préciser par antenne)','Somalia / Somaliland (to be specified per branch)','Soomaaliya / Soomaaliland','USD'),
  ('ET','Éthiopie','Ethiopia','Itoobiya','ETB'),
  ('DJ','Djibouti','Djibouti','Jabuuti','DJF');

-- Statuts réels : aucune antenne n'est enregistrée à ce jour (À CONFIRMER).
insert into branches(organization_id, code, name, city, region, country_code, status, legal_registration, latitude, longitude, notes)
select o.id, b.code, b.name, b.city, b.region, b.cc, b.status, b.reg, b.lat, b.lng, b.notes
from organizations o, (values
  ('HQ-FR','Direction internationale — Rennes','Rennes','Bretagne','FR','siege','Déclaration en préfecture transmise le 15/12/2026 — récépissé et RNA en attente',48.11170,-1.67780,'Siège statutaire'),
  ('LAS','Antenne Laascaanood','Laascaanood','Sool','SO','projet','À CONFIRMER',8.47720,47.35800,'Projet d''implantation — programme pilote Mère, Enfant et Handicap'),
  ('AWD','Antenne Borama — Awdal','Borama','Awdal','SO','en_preparation','À CONFIRMER',9.93610,43.18280,'Antenne en préparation ; terrains proposés pour un centre à vérifier'),
  ('ETH-JIG','Jijiga — Fafan','Jijiga','Fafan (Région Somali)','ET','projet','À CONFIRMER',9.35000,42.80000,'Projet d''implantation — hors art. 4 des statuts du 11/07/2026'),
  ('ETH-DD','Dire Dawa','Dire Dawa','Dire Dawa','ET','projet','À CONFIRMER',9.60090,41.85010,'Projet d''implantation — hors art. 4 des statuts du 11/07/2026'),
  ('DJI','Djibouti','Djibouti','Djibouti','DJ','projet','À CONFIRMER',11.58800,43.14500,'Projet d''implantation — hors art. 4 des statuts du 11/07/2026')
) as b(code,name,city,region,cc,status,reg,lat,lng,notes);

insert into departments(code, name_fr, name_en, pole, sort) values
  ('D01','Direction générale','General management','A. Direction et gouvernance',1),
  ('D02','Gouvernance','Governance','A. Direction et gouvernance',2),
  ('D03','Juridique et conformité','Legal and compliance','A. Direction et gouvernance',3),
  ('D04','Administration','Administration','B. Administration et ressources',4),
  ('D05','Ressources humaines','Human resources','B. Administration et ressources',5),
  ('D06','Finances et comptabilité','Finance and accounting','C. Finances et financements',6),
  ('D07','Subventions et financements','Grants and funding','C. Finances et financements',7),
  ('D08','Partenariats internationaux','International partnerships','D. Partenariats et communication',8),
  ('D09','Santé','Health','E. Programmes',9),
  ('D10','Handicap et rééducation','Disability and rehabilitation','E. Programmes',10),
  ('D11','Évacuations sanitaires','Medical evacuations','E. Programmes',11),
  ('D12','Protection de l''enfance','Child protection','E. Programmes',12),
  ('D13','Femmes et familles','Women and families','E. Programmes',13),
  ('D14','Aide alimentaire et nutrition','Food aid and nutrition','E. Programmes',14),
  ('D15','Éducation','Education','E. Programmes',15),
  ('D16','Formation professionnelle','Vocational training','E. Programmes',16),
  ('D17','Agriculture','Agriculture','E. Programmes',17),
  ('D18','Construction et infrastructures','Construction and infrastructure','E. Programmes',18),
  ('D19','Logistique et transport','Logistics and transport','F. Opérations et redevabilité',19),
  ('D20','Achats et fournisseurs','Procurement and suppliers','F. Opérations et redevabilité',20),
  ('D21','Collecte de dons','Fundraising','C. Finances et financements',21),
  ('D22','Communication et médias','Communication and media','D. Partenariats et communication',22),
  ('D23','Recherche, statistiques et MEAL','Research, statistics and MEAL','F. Opérations et redevabilité',23),
  ('D24','Qualité, audit et contrôle','Quality, audit and control','A. Direction et gouvernance',24),
  ('D25','Informatique et cybersécurité','IT and cybersecurity','B. Administration et ressources',25);

insert into roles(code, label_fr, label_en, description, is_global, sort) values
  ('super_admin','Super administrateur','Super administrator','Gestion des comptes et des rôles ; accès complet hors règles de séparation',true,1),
  ('direction','Direction internationale','International management','Lecture et écriture sur toutes les antennes ; validation au-delà de 1 000 €',true,2),
  ('branch_manager','Responsable d''antenne','Branch manager','Gestion complète de son antenne',false,3),
  ('department_head','Responsable de département','Department head','Projets, formulaires et partenaires de son périmètre',false,4),
  ('project_coordinator','Coordinateur de projet','Project coordinator','Projets, tâches, bénéficiaires, demandes de dépense',false,5),
  ('accountant','Comptable','Accountant','Budgets, dépenses, transactions, validation des dépenses',false,6),
  ('medical','Professionnel médical habilité','Authorised medical professional','Seul accès au module médical (données fictives tant que HDS non validé)',false,7),
  ('logistics','Responsable logistique','Logistics officer','Fournisseurs, achats, stocks, distributions',false,8),
  ('enumerator','Enquêteur','Enumerator','Recensement, formulaires terrain, bénéficiaires',false,9),
  ('volunteer','Bénévole','Volunteer','Lecture des projets et tâches de son antenne',false,10),
  ('partner','Partenaire externe','External partner','Aucun accès aux données internes à ce stade',false,11),
  ('auditor','Auditeur','Auditor','Lecture seule sur toutes les antennes, hors module médical',true,12);

insert into retention_rules(table_name, duration, legal_basis, action_at_end) values
  ('beneficiaries','Durée du programme + 5 ans','Intérêt légitime / consentement ; RGPD art. 5.1.e','anonymiser'),
  ('households','Durée du programme + 5 ans','Idem','anonymiser'),
  ('consents','Durée de conservation des données concernées + 5 ans','Preuve du consentement','archiver'),
  ('medical_cases','Non applicable : données fictives uniquement (HDS non validé)','Code de la santé publique L.1111-8','supprimer'),
  ('expenses','10 ans','Code de commerce L.123-22 (pièces comptables)','archiver'),
  ('transactions','10 ans','Idem','archiver'),
  ('donations','10 ans','Idem','archiver'),
  ('documents','Selon catégorie ; originaux signés sans limite','Règlement intérieur art. 20','archiver'),
  ('audit_logs','1 an glissant','Sécurité des traitements (RGPD art. 32)','supprimer'),
  ('incidents','5 ans après clôture','Protection / PSEA','archiver');

insert into programs(code, name, description, department_id, branch_id, statutory_basis, is_confidential, status)
select p.code, p.name, p.descr, d.id, b.id, p.basis, p.conf, p.status
from (values
  ('AMIRA-HOPE','AMIRA HOPE','Dossier de coordination indépendant (démarches médicales, rééducation, partenaires, financements). Ne jamais mélanger avec MAILA.','D11',null,'Art. 2 — santé maternelle et infantile ; handicap',true,'actif'),
  ('MAILA','MAILA','Dossier indépendant de coordination d''une chirurgie cardiaque pédiatrique. Ne jamais mélanger avec AMIRA HOPE.','D11',null,'Art. 2 — santé maternelle et infantile',true,'actif'),
  ('MEH-LAS','Mère, Enfant et Handicap — pilote Laascaanood','Recensement pilote de 50 familles (non représentatif), couches, aide alimentaire, mobilité.','D10','LAS','Art. 2 — handicap ; aide alimentaire au titre de la mission 8',false,'etude'),
  ('CENTRE-AWD','Centre pour enfants handicapés — Borama','Étude de faisabilité ; terrains proposés à vérifier (39×30, 22×21, 30×30 m).','D18','AWD','Art. 2 — handicap ; construction au titre de la mission 8',false,'etude'),
  ('CENTRE-LAS','Centre pour enfants handicapés — Laascaanood','Étude de faisabilité.','D18','LAS','Idem',false,'etude'),
  ('AGRI','Agriculture et sécurité alimentaire','À définir.','D17',null,'Mission générale (art. 2, 8°) — à valider par le Bureau',false,'a_definir'),
  ('EDU','Écoles et éducation','À définir.','D15',null,'Art. 2 — éducation',false,'a_definir'),
  ('ALPHA','Alphabétisation','À définir.','D15',null,'Art. 2 — alphabétisation',false,'a_definir'),
  ('FORM-PRO','Formation professionnelle','À définir.','D16',null,'Art. 2 — autonomisation économique',false,'a_definir'),
  ('FEMMES','Autonomie économique des femmes','À définir.','D13',null,'Art. 2 — autonomisation économique',false,'a_definir'),
  ('DEV-COM','Développement communautaire','À définir.','D13',null,'Mission générale (art. 2, 8°)',false,'a_definir')
) as p(code,name,descr,dep,br,basis,conf,status)
left join departments d on d.code = p.dep
left join branches b on b.code = p.br;

insert into indicators(code, name, unit, department_id, target, frequency)
select i.code, i.name, i.unit, d.id, i.target, i.freq from (values
  ('IND-01','Familles recensées (pilote Laascaanood)','familles','D23',50,'mensuel'),
  ('IND-02','Paquets de couches distribués','paquets','D14',null,'mensuel'),
  ('IND-03','Délai moyen de validation des dépenses','jours','D06',7,'mensuel'),
  ('IND-04','Formulaires validés','formulaires','D04',null,'mensuel'),
  ('IND-05','Plaintes traitées dans les 30 jours','%','D24',100,'trimestriel')
) as i(code,name,unit,dep,target,freq) join departments d on d.code = i.dep;
