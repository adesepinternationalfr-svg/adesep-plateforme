-- AIMS — ADESEP International Management System
-- Migration 0001 : schéma relationnel (référentiels, organisation, programmes, projets,
-- finances, partenaires, logistique, documents, gouvernance, MEAL, journalisation).
-- Conventions : uuid, ref lisible générée, branch_id pour le cloisonnement par antenne,
-- archived_at pour l'archivage (pas de suppression définitive), is_demo pour les données fictives.

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------- utilitaires
create table public.ref_counters (
  prefix text not null,
  year int not null,
  last_value int not null default 0,
  primary key (prefix, year)
);

create or replace function public.next_ref(p text)
returns text language plpgsql security definer set search_path = public as $$
declare n int; y int := extract(year from now())::int;
begin
  insert into ref_counters(prefix, year, last_value) values (p, y, 1)
  on conflict (prefix, year) do update set last_value = ref_counters.last_value + 1
  returning last_value into n;
  return p || '-' || y || '-' || lpad(n::text, 6, '0');
end $$;

create or replace function public.touch_updated_at()
returns trigger language plpgsql as $$
begin new.updated_at := now(); return new; end $$;

-- ---------------------------------------------------------------- référentiels
create table public.organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  legal_form text,
  legal_status text not null default 'declaration_en_attente',
  rna_number text,            -- vide tant que non reçu
  hq_city text,
  email text,
  created_at timestamptz not null default now()
);

create table public.countries (
  code text primary key,
  name_fr text not null,
  name_en text,
  name_so text,
  currency text
);

create table public.branches (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid references public.organizations(id),
  code text not null unique,
  name text not null,
  city text,
  region text,
  country_code text references public.countries(code),
  status text not null check (status in ('siege','operationnelle','en_preparation','projet','enregistree')),
  legal_registration text not null default 'À CONFIRMER',
  latitude numeric(9,5),      -- coordonnées de la ville uniquement, jamais d'un domicile
  longitude numeric(9,5),
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.departments (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,          -- D01..D25
  name_fr text not null,
  name_en text,
  name_so text,
  pole text not null,
  mission text,
  sort int not null default 0
);

create table public.roles (
  code text primary key,
  label_fr text not null,
  label_en text,
  description text,
  is_global boolean not null default false,
  sort int not null default 0
);

create table public.permissions (
  id uuid primary key default gen_random_uuid(),
  role_code text not null references public.roles(code) on delete cascade,
  resource text not null,
  action text not null check (action in ('read','create','update','validate','delete','export')),
  scope text not null check (scope in ('global','branch','own','none')),
  unique (role_code, resource, action)
);

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  full_name text,
  email text,
  phone text,
  preferred_language text not null default 'fr' check (preferred_language in ('fr','en','so')),
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.user_roles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  role_code text not null references public.roles(code),
  branch_id uuid references public.branches(id),
  department_id uuid references public.departments(id),
  granted_by uuid references public.profiles(id),
  granted_at timestamptz not null default now(),
  revoked_at timestamptz
);
create unique index user_roles_active_uq on public.user_roles
  (user_id, role_code, coalesce(branch_id, '00000000-0000-0000-0000-000000000000'::uuid),
   coalesce(department_id, '00000000-0000-0000-0000-000000000000'::uuid))
  where revoked_at is null;
create index on public.user_roles(user_id) where revoked_at is null;

create table public.retention_rules (
  table_name text primary key,
  duration text not null,
  legal_basis text,
  action_at_end text not null default 'anonymiser'
);

-- ---------------------------------------------------------------- personnes
create table public.employees (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  department_id uuid references public.departments(id),
  profile_id uuid references public.profiles(id),
  full_name text not null,
  position text,
  contract_type text check (contract_type in ('benevole','cdd','cdi','stage','prestataire','mise_a_disposition')),
  start_date date,
  end_date date,
  status text not null default 'actif' check (status in ('actif','suspendu','sorti')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.volunteers (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  department_id uuid references public.departments(id),
  full_name text not null,
  email text,
  phone text,
  skills text,
  availability text,
  start_date date,
  code_of_conduct_signed boolean not null default false,
  status text not null default 'candidat' check (status in ('candidat','actif','inactif','sorti')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- ---------------------------------------------------------------- programmes / bénéficiaires
create table public.programs (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,
  name text not null,
  description text,
  department_id uuid references public.departments(id),
  branch_id uuid references public.branches(id),
  statutory_basis text,                 -- article des statuts invoqué
  is_confidential boolean not null default false,
  status text not null default 'a_definir' check (status in ('a_definir','etude','actif','suspendu','cloture')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.households (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  program_id uuid references public.programs(id),
  head_name text not null,
  locality text,                        -- quartier / village, jamais de GPS
  phone text,
  members_count int check (members_count >= 0),
  children_count int check (children_count >= 0),
  single_mother boolean,
  monthly_income_note text,
  priority text check (priority in ('normale','elevee','urgente')),
  status text not null default 'recense' check (status in ('recense','evalue','accompagne','sorti')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.beneficiaries (
  id uuid primary key default gen_random_uuid(),
  ref text unique,                      -- ex. LAS-2026-000001
  branch_id uuid not null references public.branches(id),
  household_id uuid references public.households(id),
  program_id uuid references public.programs(id),
  first_name text not null,
  last_name text,
  sex text check (sex in ('F','M','X')),
  birth_year int check (birth_year between 1900 and 2100),
  has_disability boolean,               -- information fonctionnelle, pas de diagnostic
  mobility text check (mobility in ('autonome','aide_partielle','dependant','inconnu')),
  school_status text check (school_status in ('scolarise','non_scolarise','non_concerne','inconnu')),
  needs text[] not null default '{}',   -- couches, alimentation, mobilite, scolarite...
  consent_on_file boolean not null default false,
  status text not null default 'actif' check (status in ('actif','en_attente','sorti','anonymise')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);
create index on public.beneficiaries(branch_id);
create index on public.beneficiaries(household_id);

create table public.consents (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  beneficiary_id uuid not null references public.beneficiaries(id),
  consent_type text not null check (consent_type in ('collecte_donnees','autorisation_parentale','partage_partenaires','image','orientation_medicale')),
  given_by text not null,
  relationship text,
  given_on date not null,
  withdrawn_on date,
  document_ref text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- Module médical : DONNÉES FICTIVES UNIQUEMENT tant qu'un hébergement HDS et une AIPD
-- ne sont pas validés. La contrainte is_demo = true l'impose dans la base.
create table public.medical_cases (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  beneficiary_id uuid references public.beneficiaries(id),
  program_id uuid references public.programs(id),
  title text not null,
  summary text,
  status text not null default 'ouvert' check (status in ('ouvert','orientation','prise_en_charge','suivi','clos')),
  is_demo boolean not null default true check (is_demo),
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.medical_referrals (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  case_id uuid not null references public.medical_cases(id),
  facility text not null,
  specialty text,
  referred_on date,
  status text not null default 'envisagee' check (status in ('envisagee','demandee','acceptee','refusee','realisee')),
  is_demo boolean not null default true check (is_demo),
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.appointments (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  case_id uuid not null references public.medical_cases(id),
  scheduled_at timestamptz not null,
  facility text,
  purpose text,
  status text not null default 'prevu' check (status in ('prevu','realise','annule')),
  is_demo boolean not null default true check (is_demo),
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- ---------------------------------------------------------------- projets
create table public.projects (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  department_id uuid references public.departments(id),
  program_id uuid references public.programs(id),
  name text not null,
  description text,
  objectives text,
  manager_id uuid references public.profiles(id),
  start_date date,
  end_date date,
  status text not null default 'brouillon' check (status in ('brouillon','en_validation','actif','suspendu','cloture','archive')),
  progress int not null default 0 check (progress between 0 and 100),
  budget_planned numeric(14,2),
  currency text not null default 'EUR',
  risks text,
  final_report text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz,
  check (end_date is null or start_date is null or end_date >= start_date)
);
create index on public.projects(branch_id);

create table public.project_tasks (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  project_id uuid references public.projects(id),
  department_id uuid references public.departments(id),
  title text not null,
  description text,
  assignee_id uuid references public.profiles(id),
  due_date date,
  priority text not null default 'normale' check (priority in ('basse','normale','haute','critique')),
  status text not null default 'a_faire' check (status in ('a_faire','en_cours','bloque','termine')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);
create index on public.project_tasks(branch_id);
create index on public.project_tasks(project_id);

create table public.project_milestones (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  project_id uuid not null references public.projects(id),
  title text not null,
  due_date date,
  done boolean not null default false,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- ---------------------------------------------------------------- finances
create table public.budgets (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  project_id uuid references public.projects(id),
  name text not null,
  fiscal_year int not null,
  currency text not null default 'EUR',
  status text not null default 'brouillon' check (status in ('brouillon','soumis','valide','cloture')),
  validated_by uuid references public.profiles(id),
  validated_at timestamptz,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.budget_lines (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  budget_id uuid not null references public.budgets(id),
  category text not null,
  label text not null,
  amount_planned numeric(14,2) not null check (amount_planned >= 0),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.suppliers (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  name text not null,
  country text,
  contact text,
  category text,
  status text not null default 'actif' check (status in ('prospect','actif','suspendu')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.expenses (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  project_id uuid references public.projects(id),
  budget_line_id uuid references public.budget_lines(id),
  supplier_id uuid references public.suppliers(id),
  label text not null,
  expense_date date not null default current_date,
  amount numeric(14,2) not null check (amount > 0),
  currency text not null default 'EUR',
  fx_rate_to_eur numeric(14,6) not null default 1 check (fx_rate_to_eur > 0),
  amount_eur numeric(14,2) generated always as (round(amount * fx_rate_to_eur, 2)) stored,
  receipt_ref text,
  status text not null default 'brouillon' check (status in ('brouillon','soumise','validee','rejetee','payee')),
  requested_by uuid default auth.uid() references public.profiles(id),
  approved_by uuid references public.profiles(id),
  approved_at timestamptz,
  rejection_reason text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);
create index on public.expenses(branch_id);

create table public.transactions (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  kind text not null check (kind in ('recette','depense','virement_interne')),
  tx_date date not null default current_date,
  label text not null,
  amount numeric(14,2) not null check (amount > 0),
  currency text not null default 'EUR',
  fx_rate_to_eur numeric(14,6) not null default 1 check (fx_rate_to_eur > 0),
  amount_eur numeric(14,2) generated always as (round(amount * fx_rate_to_eur, 2)) stored,
  method text check (method in ('caisse','banque','mobile_money','autre')),
  expense_id uuid references public.expenses(id),
  proof_ref text,
  reconciled boolean not null default false,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.donations (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  donor_name text,
  is_anonymous boolean not null default false,
  donor_type text check (donor_type in ('particulier','entreprise','fondation','association','autre')),
  kind text not null check (kind in ('financier','materiel','service')),
  amount numeric(14,2) check (amount >= 0),
  currency text not null default 'EUR',
  received_on date,
  campaign text,
  tax_receipt_status text not null default 'non_emis_eligibilite_a_verifier',
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- ---------------------------------------------------------------- partenaires / financements
create table public.partners (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid references public.branches(id),      -- null = partenaire international
  name text not null,
  category text not null check (category in ('fondation','ong','ambassade','institution_ue','nations_unies','collectivite','entreprise','universite','hopital','organisation_religieuse','diaspora','bailleur','donateur','mentor','autre')),
  support_types text[] not null default '{}',          -- financier, materiel, formation, mentorat, technique
  country text,
  contact_name text,
  contact_email text,
  website text,
  relationship_status text not null default 'identifie' check (relationship_status in ('identifie','contacte','en_discussion','partenaire','inactif')),
  next_action text,
  next_action_date date,
  notes text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.agreements (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  partner_id uuid not null references public.partners(id),
  title text not null,
  signed_on date,
  start_date date,
  end_date date,
  status text not null default 'projet' check (status in ('projet','en_negociation','signee','expiree','resiliee')),
  document_ref text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.grant_applications (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  partner_id uuid references public.partners(id),
  program_name text not null,
  eligibility text,
  amount_requested numeric(14,2),
  currency text not null default 'EUR',
  cofunding_required text,
  deadline date,
  documents_required text,
  source_url text,
  verified_on date,
  status text not null default 'identifie' check (status in ('identifie','en_preparation','soumis','accepte','refuse','abandonne')),
  owner_id uuid references public.profiles(id),
  next_action text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.grants (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  partner_id uuid references public.partners(id),
  application_id uuid references public.grant_applications(id),
  project_id uuid references public.projects(id),
  title text not null,
  amount numeric(14,2) check (amount >= 0),
  currency text not null default 'EUR',
  status text not null default 'sollicite' check (status in ('sollicite','promis','contractualise','recu')),
  earmarked boolean not null default true,
  start_date date,
  end_date date,
  reporting_deadline date,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- ---------------------------------------------------------------- achats / stocks / distributions
create table public.purchase_requests (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  project_id uuid references public.projects(id),
  title text not null,
  justification text,
  estimated_amount numeric(14,2) check (estimated_amount >= 0),
  currency text not null default 'EUR',
  quotes_compared int not null default 0 check (quotes_compared >= 0),
  status text not null default 'brouillon' check (status in ('brouillon','soumise','validee','rejetee','commandee')),
  requested_by uuid default auth.uid() references public.profiles(id),
  approved_by uuid references public.profiles(id),
  approved_at timestamptz,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.purchase_orders (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  purchase_request_id uuid references public.purchase_requests(id),
  supplier_id uuid references public.suppliers(id),
  amount numeric(14,2) check (amount >= 0),
  currency text not null default 'EUR',
  ordered_on date,
  status text not null default 'emis' check (status in ('emis','recu_partiellement','recu','annule')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.warehouses (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  name text not null,
  location_label text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.inventory_items (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  warehouse_id uuid references public.warehouses(id),
  name text not null,
  category text check (category in ('couches','alimentation','hygiene','medical','mobilite','scolaire','vetements','autre')),
  unit text not null default 'unité',
  lot_number text,
  expiry_date date,
  min_stock numeric(14,2) not null default 0 check (min_stock >= 0),
  quantity numeric(14,2) not null default 0 check (quantity >= 0),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.stock_movements (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  item_id uuid not null references public.inventory_items(id),
  kind text not null check (kind in ('entree','sortie','ajustement_plus','ajustement_moins')),
  quantity numeric(14,2) not null check (quantity > 0),
  moved_on date not null default current_date,
  reason text,
  source_ref text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.distributions (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  project_id uuid references public.projects(id),
  title text not null,
  distributed_on date,
  location_label text,
  status text not null default 'planifiee' check (status in ('planifiee','realisee','annulee')),
  notes text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.distribution_items (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  distribution_id uuid not null references public.distributions(id),
  item_id uuid not null references public.inventory_items(id),
  household_id uuid references public.households(id),
  beneficiary_id uuid references public.beneficiaries(id),
  quantity numeric(14,2) not null check (quantity > 0),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- ---------------------------------------------------------------- documents et formulaires
create table public.document_templates (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,
  title text not null,
  category text not null,
  department_id uuid references public.departments(id),
  version text not null default '1.0',
  languages text[] not null default '{fr}',
  file_url text,
  confidentiality text not null default 'interne' check (confidentiality in ('public','interne','confidentiel','strict')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.form_templates (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,
  title_fr text not null,
  title_en text,
  title_so text,
  category text not null,
  department_id uuid references public.departments(id),
  version text not null default '1.0',
  schema jsonb not null default '{"sections":[]}'::jsonb,   -- moteur de formulaires configurable
  confidentiality text not null default 'interne' check (confidentiality in ('public','interne','confidentiel','strict')),
  retention text,
  source text,                                             -- origine (ex. Kit LAS du Drive)
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.form_submissions (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  template_id uuid not null references public.form_templates(id),
  language text not null default 'fr',
  data jsonb not null default '{}'::jsonb,
  status text not null default 'brouillon' check (status in ('brouillon','soumis','valide','a_corriger','archive')),
  submitted_by uuid references public.profiles(id),
  submitted_at timestamptz,
  reviewed_by uuid references public.profiles(id),
  reviewed_at timestamptz,
  review_comment text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.documents (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  department_id uuid references public.departments(id),
  title text not null,
  category text,
  binder_section text,          -- classeur physique : section / intercalaire
  physical_location text,
  drive_url text,
  version text not null default '1.0',
  confidentiality text not null default 'interne' check (confidentiality in ('public','interne','confidentiel','strict')),
  status text not null default 'travail' check (status in ('travail','valide','officiel','archive')),
  is_signed_original boolean not null default false,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.reports (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  kind text not null check (kind in ('mensuel','trimestriel','annuel','bailleur','audit')),
  title text not null,
  period_start date,
  period_end date,
  content jsonb not null default '{}'::jsonb,
  status text not null default 'brouillon' check (status in ('brouillon','soumis','valide')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

-- ---------------------------------------------------------------- gouvernance / redevabilité
create table public.meetings (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  kind text not null check (kind in ('bureau','ago','age','ca','equipe','antenne')),
  title text not null,
  held_on date,
  minutes text,
  status text not null default 'prevue' check (status in ('prevue','tenue','annulee')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.decisions (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  meeting_id uuid references public.meetings(id),
  title text not null,
  description text,
  decided_on date,
  owner_id uuid references public.profiles(id),
  due_date date,
  status text not null default 'a_executer' check (status in ('a_executer','en_cours','executee','abandonnee')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.incidents (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  kind text not null check (kind in ('securite','protection_enfance','psea','fraude','donnees','autre')),
  description text not null,
  occurred_on date,
  severity text not null default 'moyenne' check (severity in ('faible','moyenne','elevee','critique')),
  status text not null default 'ouvert' check (status in ('ouvert','en_traitement','clos')),
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.complaints (
  id uuid primary key default gen_random_uuid(),
  ref text unique,
  branch_id uuid not null references public.branches(id),
  channel text check (channel in ('oral','telephone','email','boite','formulaire','autre')),
  description text not null,
  received_on date not null default current_date,
  status text not null default 'recue' check (status in ('recue','en_traitement','repondue','close')),
  response text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.notifications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  title text not null,
  body text,
  link text,
  read_at timestamptz,
  created_at timestamptz not null default now()
);

create table public.audit_logs (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  actor uuid,
  table_name text not null,
  record_id uuid,
  action text not null,
  branch_id uuid
);
create index on public.audit_logs(at desc);

create table public.indicators (
  id uuid primary key default gen_random_uuid(),
  code text not null unique,
  name text not null,
  unit text,
  department_id uuid references public.departments(id),
  program_id uuid references public.programs(id),
  target numeric(14,2),
  frequency text check (frequency in ('mensuel','trimestriel','annuel')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

create table public.indicator_results (
  id uuid primary key default gen_random_uuid(),
  branch_id uuid not null references public.branches(id),
  indicator_id uuid not null references public.indicators(id),
  period_start date not null,
  period_end date not null,
  value numeric(14,2) not null,
  source text,
  is_demo boolean not null default false,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);
