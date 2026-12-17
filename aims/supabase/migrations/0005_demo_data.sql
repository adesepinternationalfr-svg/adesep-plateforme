-- AIMS — Migration 0005 : jeu de démonstration ENTIÈREMENT FICTIF (is_demo = true).
-- Aucune personne, aucun partenaire et aucun montant réels. À supprimer avant mise en service réelle :
--   select public.purge_demo_data();   (fonction en fin de fichier, super administrateur)

do $$
declare
  las uuid := (select id from branches where code='LAS');
  awd uuid := (select id from branches where code='AWD');
  hq  uuid := (select id from branches where code='HQ-FR');
  meh uuid := (select id from programs where code='MEH-LAS');
  cawd uuid := (select id from programs where code='CENTRE-AWD');
  d10 uuid := (select id from departments where code='D10');
  d14 uuid := (select id from departments where code='D14');
  d18 uuid := (select id from departments where code='D18');
  d07 uuid := (select id from departments where code='D07');
  p1 uuid; p2 uuid; p3 uuid; b1 uuid; bl1 uuid; bl2 uuid; bl3 uuid; w1 uuid;
  i1 uuid; i2 uuid; i3 uuid; part uuid; sup uuid; dist uuid; h uuid; k int;
begin
  insert into projects(branch_id, department_id, program_id, name, description, objectives, start_date, end_date, status, progress, budget_planned, currency, risks, is_demo)
  values (las, d10, meh, '[DÉMO] Recensement pilote de 50 familles', 'Projet fictif de démonstration.', 'Recenser 50 familles avec consentement parental ; évaluer les besoins en couches et alimentation.', '2027-01-15', '2027-06-30', 'actif', 20, 4500, 'USD', 'Accès terrain ; disponibilité des enquêteurs ; relecture somalie.', true)
  returning id into p1;
  insert into projects(branch_id, department_id, program_id, name, description, objectives, start_date, end_date, status, progress, budget_planned, currency, is_demo)
  values (awd, d18, cawd, '[DÉMO] Étude de faisabilité — centre de Borama', 'Projet fictif de démonstration.', 'Vérifier les documents fonciers des trois terrains proposés ; chiffrer trois scénarios.', '2027-02-01', '2027-09-30', 'brouillon', 0, 8000, 'USD', true)
  returning id into p2;
  insert into projects(branch_id, department_id, name, description, start_date, status, progress, budget_planned, currency, is_demo)
  values (hq, d07, '[DÉMO] Dossier de financement fondation (fictif)', 'Projet fictif de démonstration.', '2027-01-05', 'en_validation', 10, 0, 'EUR', true)
  returning id into p3;

  insert into project_tasks(branch_id, project_id, department_id, title, due_date, priority, status, is_demo) values
    (las, p1, d10, 'Traduire et relire le questionnaire en somali', current_date + 7, 'haute', 'en_cours', true),
    (las, p1, d10, 'Former 4 enquêteurs (fictifs)', current_date + 14, 'normale', 'a_faire', true),
    (las, p1, d14, 'Relever les prix locaux des couches', current_date - 3, 'haute', 'a_faire', true),
    (las, p1, d10, 'Paramétrer le formulaire dans KoboToolbox', current_date + 21, 'normale', 'a_faire', true),
    (awd, p2, d18, 'Obtenir les documents fonciers des terrains', current_date + 30, 'critique', 'bloque', true),
    (hq, p3, d07, 'Vérifier l''éligibilité (récépissé requis)', current_date + 10, 'haute', 'a_faire', true),
    (hq, null, null, 'Recevoir le récépissé de déclaration et le numéro RNA', current_date + 20, 'critique', 'en_cours', true);

  insert into project_milestones(branch_id, project_id, title, due_date, done, is_demo) values
    (las, p1, 'Questionnaire validé', current_date + 10, false, true),
    (las, p1, '50 familles recensées', '2027-04-30', false, true),
    (awd, p2, 'Rapport de faisabilité', '2027-09-15', false, true);

  insert into budgets(branch_id, project_id, name, fiscal_year, currency, status, is_demo)
  values (las, p1, '[DÉMO] Budget recensement pilote', 2027, 'USD', 'soumis', true) returning id into b1;
  insert into budget_lines(branch_id, budget_id, category, label, amount_planned, is_demo) values (las, b1, 'Personnel', 'Indemnités enquêteurs', 1800, true) returning id into bl1;
  insert into budget_lines(branch_id, budget_id, category, label, amount_planned, is_demo) values (las, b1, 'Transport', 'Déplacements terrain', 900, true) returning id into bl2;
  insert into budget_lines(branch_id, budget_id, category, label, amount_planned, is_demo) values (las, b1, 'Fournitures', 'Téléphones Android et impressions', 1800, true) returning id into bl3;

  insert into suppliers(branch_id, name, country, contact, category, status, is_demo)
  values (las, '[DÉMO] Fournisseur fictif Laascaanood', 'SO', '—', 'Hygiène', 'prospect', true) returning id into sup;

  insert into expenses(branch_id, project_id, budget_line_id, supplier_id, label, amount, currency, fx_rate_to_eur, status, is_demo) values
    (las, p1, bl2, null, '[DÉMO] Location véhicule — repérage', 120, 'USD', 0.92, 'soumise', true),
    (las, p1, bl3, sup, '[DÉMO] Impression des questionnaires', 45, 'USD', 0.92, 'brouillon', true);

  insert into partners(branch_id, name, category, support_types, country, relationship_status, next_action, next_action_date, notes, is_demo) values
    (null, '[DÉMO] Hôpital Exemple (fictif)', 'hopital', '{technique,formation}', 'FR', 'identifie', null, null, 'Fictif.', true);
  insert into partners(branch_id, name, category, support_types, country, relationship_status, next_action, next_action_date, notes, is_demo) values
    (null, '[DÉMO] Fondation Exemple (fictive)', 'fondation', '{financier}', 'FR', 'identifie', 'Vérifier les critères d''éligibilité', current_date + 15, 'Partenaire fictif de démonstration — aucun lien réel.', true)
  returning id into part;

  insert into grant_applications(branch_id, partner_id, program_name, eligibility, amount_requested, currency, deadline, documents_required, status, next_action, is_demo)
  values (hq, part, '[DÉMO] Appel à projets fictif', 'Association déclarée depuis plus d''un an (exemple)', 15000, 'EUR', current_date + 25, 'Statuts, récépissé, budget, RIB', 'identifie', 'Attendre le récépissé', true);

  insert into grants(branch_id, partner_id, title, amount, currency, status, is_demo)
  values (hq, part, '[DÉMO] Subvention sollicitée (fictive)', 15000, 'EUR', 'sollicite', true);

  insert into warehouses(branch_id, name, location_label, is_demo) values (las, '[DÉMO] Local de stockage', 'Laascaanood (ville)', true) returning id into w1;
  insert into inventory_items(branch_id, warehouse_id, name, category, unit, lot_number, expiry_date, min_stock, is_demo)
    values (las, w1, 'Couches taille 4 (paquet)', 'couches', 'paquet', 'DEMO-L01', null, 20, true) returning id into i1;
  insert into inventory_items(branch_id, warehouse_id, name, category, unit, lot_number, expiry_date, min_stock, is_demo)
    values (las, w1, 'Lait infantile (boîte)', 'alimentation', 'boîte', 'DEMO-L02', current_date + 20, 10, true) returning id into i2;
  insert into inventory_items(branch_id, warehouse_id, name, category, unit, min_stock, is_demo)
    values (las, w1, 'Savon (pain)', 'hygiene', 'pièce', 30, true) returning id into i3;
  insert into stock_movements(branch_id, item_id, kind, quantity, reason, is_demo) values
    (las, i1, 'entree', 60, 'Réception fictive', true),
    (las, i2, 'entree', 12, 'Réception fictive', true),
    (las, i3, 'entree', 25, 'Réception fictive', true);

  for k in 1..6 loop
    insert into households(branch_id, program_id, head_name, locality, members_count, children_count, single_mother, priority, status, is_demo)
    values (las, meh, 'Famille Démo ' || lpad(k::text,2,'0'), 'Quartier fictif ' || (1 + k % 3), 4 + k % 3, 2 + k % 2, k % 2 = 0, case when k % 3 = 0 then 'urgente' else 'normale' end, 'recense', true)
    returning id into h;
    insert into beneficiaries(branch_id, household_id, program_id, first_name, last_name, sex, birth_year, has_disability, mobility, school_status, needs, consent_on_file, is_demo)
    values (las, h, meh, 'Enfant Démo ' || lpad(k::text,2,'0'), null, case when k % 2 = 0 then 'F' else 'M' end, 2018 + k % 6, true,
            (array['autonome','aide_partielle','dependant'])[1 + k % 3], 'non_scolarise', '{couches,alimentation}', true, true);
  end loop;

  insert into distributions(branch_id, project_id, title, distributed_on, location_label, status, is_demo)
  values (las, p1, '[DÉMO] Distribution test couches', current_date, 'Laascaanood (ville)', 'realisee', true) returning id into dist;
  insert into distribution_items(branch_id, distribution_id, item_id, household_id, quantity, is_demo)
  select las, dist, i1, id, 4, true from households where branch_id = las and is_demo order by ref limit 6;

  insert into medical_cases(branch_id, title, summary, status, is_demo)
  values (las, '[DÉMO] Dossier fictif — orientation rééducation', 'Dossier entièrement fictif pour tester les droits d''accès. Aucune donnée réelle autorisée.', 'ouvert', true);

  insert into documents(branch_id, title, category, binder_section, physical_location, drive_url, status, confidentiality, is_signed_original, is_demo) values
    (hq, 'Statuts du 11/07/2026 (version déposée)', 'Juridique', '01 — Juridique & enregistrement', 'Classeur maître siège — section 01', null, 'officiel', 'interne', true, true),
    (hq, 'Analyse des statuts V2 / V3', 'Juridique', '01 — Juridique & enregistrement', null, 'https://docs.google.com/document/d/1s6CBBltUtTzc62rQELMjBVj8u2Px9w7wzMy-2e9x3mk/edit', 'travail', 'interne', false, true),
    (las, 'Kit des 12 formulaires Laascaanood', 'Formulaires', '06 — Programmes', 'Classeur antenne LAS', null, 'valide', 'interne', false, true);

  insert into meetings(branch_id, kind, title, held_on, status, is_demo) values (hq, 'bureau', '[DÉMO] Réunion de Bureau fictive', current_date + 7, 'prevue', true);
  insert into decisions(branch_id, title, description, decided_on, due_date, status, is_demo)
  values (hq, '[DÉMO] Choisir le scénario technique', 'Décision fictive de démonstration.', current_date, current_date + 14, 'a_executer', true);
end $$;

