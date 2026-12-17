# Dictionnaire des données — AIMS

Généré le 17/12/2026 à partir de la base Supabase `adesep-aims` (52 tables, schéma `public`). « NN » = obligatoire.

Conventions communes : `id` (uuid), `ref` (référence lisible générée automatiquement, ex. `PRJ-LAS-2026-000001`, bénéficiaires `LAS-2026-000001`), `branch_id` (cloisonnement par implantation), `is_demo` (donnée fictive), `created_by`/`created_at`/`updated_at`, `archived_at` (archivage au lieu de suppression).

## `agreements` — Conventions

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `partner_id` | uuid NN |
| `title` | text NN |
| `signed_on` | date |
| `start_date` | date |
| `end_date` | date |
| `status` | text NN |
| `document_ref` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `appointments` — Rendez-vous — fictifs

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `case_id` | uuid NN |
| `scheduled_at` | timestamp with time zone NN |
| `facility` | text |
| `purpose` | text |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `audit_logs` — Journal d'audit (qui / quoi / quand)

| Colonne | Type |
|---|---|
| `id` | bigint NN |
| `at` | timestamp with time zone NN |
| `actor` | uuid |
| `table_name` | text NN |
| `record_id` | uuid |
| `action` | text NN |
| `branch_id` | uuid |

## `beneficiaries` — Bénéficiaires (réf. LAS-AAAA-NNNNNN), sans donnée médicale

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `household_id` | uuid |
| `program_id` | uuid |
| `first_name` | text NN |
| `last_name` | text |
| `sex` | text |
| `birth_year` | integer |
| `has_disability` | boolean |
| `mobility` | text |
| `school_status` | text |
| `needs` | _text NN |
| `consent_on_file` | boolean NN |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `branches` — Implantations (statut réel, coordonnées de ville)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `organization_id` | uuid |
| `code` | text NN |
| `name` | text NN |
| `city` | text |
| `region` | text |
| `country_code` | text |
| `status` | text NN |
| `legal_registration` | text NN |
| `latitude` | numeric |
| `longitude` | numeric |
| `notes` | text |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `budget_lines` — Lignes budgétaires

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `budget_id` | uuid NN |
| `category` | text NN |
| `label` | text NN |
| `amount_planned` | numeric NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `budgets` — Budgets

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `project_id` | uuid |
| `name` | text NN |
| `fiscal_year` | integer NN |
| `currency` | text NN |
| `status` | text NN |
| `validated_by` | uuid |
| `validated_at` | timestamp with time zone |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `complaints` — Plaintes

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `channel` | text |
| `description` | text NN |
| `received_on` | date NN |
| `status` | text NN |
| `response` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `consents` — Consentements et autorisations parentales

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `beneficiary_id` | uuid NN |
| `consent_type` | text NN |
| `given_by` | text NN |
| `relationship` | text |
| `given_on` | date NN |
| `withdrawn_on` | date |
| `document_ref` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `countries` — Pays et devise par défaut

| Colonne | Type |
|---|---|
| `code` | text NN |
| `name_fr` | text NN |
| `name_en` | text |
| `name_so` | text |
| `currency` | text |

## `decisions` — Décisions

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `meeting_id` | uuid |
| `title` | text NN |
| `description` | text |
| `decided_on` | date |
| `owner_id` | uuid |
| `due_date` | date |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `departments` — 25 départements fonctionnels

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `code` | text NN |
| `name_fr` | text NN |
| `name_en` | text |
| `name_so` | text |
| `pole` | text NN |
| `mission` | text |
| `sort` | integer NN |

## `distribution_items` — Lignes de distribution (décrémentent le stock)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `distribution_id` | uuid NN |
| `item_id` | uuid NN |
| `household_id` | uuid |
| `beneficiary_id` | uuid |
| `quantity` | numeric NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `distributions` — Distributions

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `project_id` | uuid |
| `title` | text NN |
| `distributed_on` | date |
| `location_label` | text |
| `status` | text NN |
| `notes` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `document_templates` — Modèles de documents

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `code` | text NN |
| `title` | text NN |
| `category` | text NN |
| `department_id` | uuid |
| `version` | text NN |
| `languages` | _text NN |
| `file_url` | text |
| `confidentiality` | text NN |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `documents` — Registre documentaire / classeurs physiques

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `department_id` | uuid |
| `title` | text NN |
| `category` | text |
| `binder_section` | text |
| `physical_location` | text |
| `drive_url` | text |
| `version` | text NN |
| `confidentiality` | text NN |
| `status` | text NN |
| `is_signed_original` | boolean NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `donations` — Dons

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `donor_name` | text |
| `is_anonymous` | boolean NN |
| `donor_type` | text |
| `kind` | text NN |
| `amount` | numeric |
| `currency` | text NN |
| `received_on` | date |
| `campaign` | text |
| `tax_receipt_status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `employees` — Personnel

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `department_id` | uuid |
| `profile_id` | uuid |
| `full_name` | text NN |
| `position` | text |
| `contract_type` | text |
| `start_date` | date |
| `end_date` | date |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `expenses` — Dépenses avec circuit de validation

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `project_id` | uuid |
| `budget_line_id` | uuid |
| `supplier_id` | uuid |
| `label` | text NN |
| `expense_date` | date NN |
| `amount` | numeric NN |
| `currency` | text NN |
| `fx_rate_to_eur` | numeric NN |
| `amount_eur` | numeric |
| `receipt_ref` | text |
| `status` | text NN |
| `requested_by` | uuid |
| `approved_by` | uuid |
| `approved_at` | timestamp with time zone |
| `rejection_reason` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `form_submissions` — Formulaires remplis et circuit

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `template_id` | uuid NN |
| `language` | text NN |
| `data` | jsonb NN |
| `status` | text NN |
| `submitted_by` | uuid |
| `submitted_at` | timestamp with time zone |
| `reviewed_by` | uuid |
| `reviewed_at` | timestamp with time zone |
| `review_comment` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `form_templates` — Moteur de formulaires (schéma JSON)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `code` | text NN |
| `title_fr` | text NN |
| `title_en` | text |
| `title_so` | text |
| `category` | text NN |
| `department_id` | uuid |
| `version` | text NN |
| `schema` | jsonb NN |
| `confidentiality` | text NN |
| `retention` | text |
| `source` | text |
| `is_active` | boolean NN |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `grant_applications` — Candidatures / appels

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `partner_id` | uuid |
| `program_name` | text NN |
| `eligibility` | text |
| `amount_requested` | numeric |
| `currency` | text NN |
| `cofunding_required` | text |
| `deadline` | date |
| `documents_required` | text |
| `source_url` | text |
| `verified_on` | date |
| `status` | text NN |
| `owner_id` | uuid |
| `next_action` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `grants` — Subventions (sollicité, promis, contractualisé, reçu)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `partner_id` | uuid |
| `application_id` | uuid |
| `project_id` | uuid |
| `title` | text NN |
| `amount` | numeric |
| `currency` | text NN |
| `status` | text NN |
| `earmarked` | boolean NN |
| `start_date` | date |
| `end_date` | date |
| `reporting_deadline` | date |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `households` — Familles recensées (sans GPS)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `program_id` | uuid |
| `head_name` | text NN |
| `locality` | text |
| `phone` | text |
| `members_count` | integer |
| `children_count` | integer |
| `single_mother` | boolean |
| `monthly_income_note` | text |
| `priority` | text |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `incidents` — Incidents (protection, PSEA, fraude)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `kind` | text NN |
| `description` | text NN |
| `occurred_on` | date |
| `severity` | text NN |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `indicator_results` — Résultats d'indicateurs

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `indicator_id` | uuid NN |
| `period_start` | date NN |
| `period_end` | date NN |
| `value` | numeric NN |
| `source` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `indicators` — Indicateurs MEAL

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `code` | text NN |
| `name` | text NN |
| `unit` | text |
| `department_id` | uuid |
| `program_id` | uuid |
| `target` | numeric |
| `frequency` | text |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `inventory_items` — Articles en stock (lots, péremption)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `warehouse_id` | uuid |
| `name` | text NN |
| `category` | text |
| `unit` | text NN |
| `lot_number` | text |
| `expiry_date` | date |
| `min_stock` | numeric NN |
| `quantity` | numeric NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `medical_cases` — Dossiers médicaux — FICTIFS UNIQUEMENT (contrainte is_demo)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `beneficiary_id` | uuid |
| `program_id` | uuid |
| `title` | text NN |
| `summary` | text |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `medical_referrals` — Orientations médicales — fictives

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `case_id` | uuid NN |
| `facility` | text NN |
| `specialty` | text |
| `referred_on` | date |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `meetings` — Réunions

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `kind` | text NN |
| `title` | text NN |
| `held_on` | date |
| `minutes` | text |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `notifications` — Notifications

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `user_id` | uuid NN |
| `title` | text NN |
| `body` | text |
| `link` | text |
| `read_at` | timestamp with time zone |
| `created_at` | timestamp with time zone NN |

## `organizations` — Organisation (ADESEP INTERNATIONAL)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `name` | text NN |
| `legal_form` | text |
| `legal_status` | text NN |
| `rna_number` | text |
| `hq_city` | text |
| `email` | text |
| `created_at` | timestamp with time zone NN |

## `partners` — CRM partenaires

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid |
| `name` | text NN |
| `category` | text NN |
| `support_types` | _text NN |
| `country` | text |
| `contact_name` | text |
| `contact_email` | text |
| `website` | text |
| `relationship_status` | text NN |
| `next_action` | text |
| `next_action_date` | date |
| `notes` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `permissions` — Matrice de permissions documentaire (le contrôle effectif est dans les politiques RLS)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `role_code` | text NN |
| `resource` | text NN |
| `action` | text NN |
| `scope` | text NN |

## `profiles` — Profil de chaque compte

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `full_name` | text |
| `email` | text |
| `phone` | text |
| `preferred_language` | text NN |
| `is_active` | boolean NN |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |

## `programs` — Programmes (AMIRA HOPE, MAILA, MEH-LAS, centres…)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `code` | text NN |
| `name` | text NN |
| `description` | text |
| `department_id` | uuid |
| `branch_id` | uuid |
| `statutory_basis` | text |
| `is_confidential` | boolean NN |
| `status` | text NN |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `project_milestones` — Jalons

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `project_id` | uuid NN |
| `title` | text NN |
| `due_date` | date |
| `done` | boolean NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `project_tasks` — Tâches

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `project_id` | uuid |
| `department_id` | uuid |
| `title` | text NN |
| `description` | text |
| `assignee_id` | uuid |
| `due_date` | date |
| `priority` | text NN |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `projects` — Projets

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `department_id` | uuid |
| `program_id` | uuid |
| `name` | text NN |
| `description` | text |
| `objectives` | text |
| `manager_id` | uuid |
| `start_date` | date |
| `end_date` | date |
| `status` | text NN |
| `progress` | integer NN |
| `budget_planned` | numeric |
| `currency` | text NN |
| `risks` | text |
| `final_report` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `purchase_orders` — Bons de commande

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `purchase_request_id` | uuid |
| `supplier_id` | uuid |
| `amount` | numeric |
| `currency` | text NN |
| `ordered_on` | date |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `purchase_requests` — Demandes d'achat

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `project_id` | uuid |
| `title` | text NN |
| `justification` | text |
| `estimated_amount` | numeric |
| `currency` | text NN |
| `quotes_compared` | integer NN |
| `status` | text NN |
| `requested_by` | uuid |
| `approved_by` | uuid |
| `approved_at` | timestamp with time zone |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `ref_counters` — Compteurs de références (accès interne seulement)

| Colonne | Type |
|---|---|
| `prefix` | text NN |
| `year` | integer NN |
| `last_value` | integer NN |

## `reports` — Rapports

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `kind` | text NN |
| `title` | text NN |
| `period_start` | date |
| `period_end` | date |
| `content` | jsonb NN |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `retention_rules` — Durées de conservation

| Colonne | Type |
|---|---|
| `table_name` | text NN |
| `duration` | text NN |
| `legal_basis` | text |
| `action_at_end` | text NN |

## `roles` — 12 rôles

| Colonne | Type |
|---|---|
| `code` | text NN |
| `label_fr` | text NN |
| `label_en` | text |
| `description` | text |
| `is_global` | boolean NN |
| `sort` | integer NN |

## `stock_movements` — Mouvements de stock (non modifiables)

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `item_id` | uuid NN |
| `kind` | text NN |
| `quantity` | numeric NN |
| `moved_on` | date NN |
| `reason` | text |
| `source_ref` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `suppliers` — Fournisseurs

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `name` | text NN |
| `country` | text |
| `contact` | text |
| `category` | text |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `transactions` — Journal de caisse / banque

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `kind` | text NN |
| `tx_date` | date NN |
| `label` | text NN |
| `amount` | numeric NN |
| `currency` | text NN |
| `fx_rate_to_eur` | numeric NN |
| `amount_eur` | numeric |
| `method` | text |
| `expense_id` | uuid |
| `proof_ref` | text |
| `reconciled` | boolean NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `user_roles` — Attribution des rôles (par implantation ou global), révocable

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `user_id` | uuid NN |
| `role_code` | text NN |
| `branch_id` | uuid |
| `department_id` | uuid |
| `granted_by` | uuid |
| `granted_at` | timestamp with time zone NN |
| `revoked_at` | timestamp with time zone |

## `volunteers` — Bénévoles

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `ref` | text |
| `branch_id` | uuid NN |
| `department_id` | uuid |
| `full_name` | text NN |
| `email` | text |
| `phone` | text |
| `skills` | text |
| `availability` | text |
| `start_date` | date |
| `code_of_conduct_signed` | boolean NN |
| `status` | text NN |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |

## `warehouses` — Entrepôts

| Colonne | Type |
|---|---|
| `id` | uuid NN |
| `branch_id` | uuid NN |
| `name` | text NN |
| `location_label` | text |
| `is_demo` | boolean NN |
| `created_by` | uuid |
| `created_at` | timestamp with time zone NN |
| `updated_at` | timestamp with time zone NN |
| `archived_at` | timestamp with time zone |
