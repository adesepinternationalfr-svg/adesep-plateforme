-- AIMS — Migration 0002 : fonctions d'habilitation, déclencheurs métier, journalisation,
-- politiques Row Level Security (contrôle des accès dans la base, pas seulement dans l'interface).

-- ============================================================ habilitations
-- Rôles : super_admin, direction, branch_manager, department_head, project_coordinator,
-- accountant, medical, logistics, enumerator, volunteer, partner, auditor.
-- Un rôle avec branch_id NULL vaut pour toutes les antennes (ex. comptable international).

create or replace function public.is_member() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from user_roles ur join profiles p on p.id = ur.user_id
                 where ur.user_id = auth.uid() and ur.revoked_at is null and p.is_active)
$$;

create or replace function public.has_role(r text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from user_roles ur join profiles p on p.id = ur.user_id
                 where ur.user_id = auth.uid() and ur.role_code = r and ur.revoked_at is null and p.is_active)
$$;

create or replace function public.is_super_admin() returns boolean
language sql stable security definer set search_path = public as $$ select public.has_role('super_admin') $$;

create or replace function public.is_global_writer() returns boolean
language sql stable security definer set search_path = public as $$
  select public.has_role('super_admin') or public.has_role('direction')
$$;

create or replace function public.is_global_reader() returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_global_writer() or public.has_role('auditor')
$$;

create or replace function public.has_branch_role(b uuid, rs text[]) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from user_roles ur join profiles p on p.id = ur.user_id
                 where ur.user_id = auth.uid() and ur.revoked_at is null and p.is_active
                   and ur.role_code = any(rs)
                   and (ur.branch_id = b or ur.branch_id is null))
$$;

-- lecture opérationnelle (projets, tâches, stocks...) : tout rôle interne de l'antenne
create or replace function public.can_read_branch(b uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_global_reader() or public.has_branch_role(b, array[
    'branch_manager','department_head','project_coordinator','accountant','medical',
    'logistics','enumerator','volunteer'])
$$;

-- lecture des données personnelles de bénéficiaires
create or replace function public.can_read_people(b uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_global_reader() or public.has_branch_role(b, array[
    'branch_manager','department_head','project_coordinator','enumerator','medical'])
$$;

-- lecture financière
create or replace function public.can_read_finance(b uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_global_reader() or public.has_branch_role(b, array[
    'branch_manager','accountant','project_coordinator','department_head','logistics'])
$$;

-- lecture confidentielle (incidents, plaintes) : direction, audit, responsable d'antenne
create or replace function public.can_read_confidential(b uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_global_reader() or public.has_branch_role(b, array['branch_manager'])
$$;

-- médical : professionnel médical habilité de l'antenne, ou super administrateur
create or replace function public.can_access_medical(b uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_super_admin() or public.has_branch_role(b, array['medical'])
$$;

create or replace function public.can_write_branch(b uuid, rs text[]) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_global_writer() or public.has_branch_role(b, rs)
$$;

-- ============================================================ profils
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into profiles(id, email, full_name)
  values (new.id, new.email, coalesce(new.raw_user_meta_data->>'full_name', split_part(new.email, '@', 1)))
  on conflict (id) do nothing;
  return new;
end $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- ============================================================ références lisibles
create or replace function public.set_ref() returns trigger
language plpgsql security definer set search_path = public as $$
declare b text; code text := coalesce(TG_ARGV[0], ''); pfx text;
begin
  if new.ref is not null and new.ref <> '' then return new; end if;
  select br.code into b from branches br where br.id = nullif(to_jsonb(new)->>'branch_id', '')::uuid;
  pfx := concat_ws('-', nullif(code, ''), coalesce(b, 'HQ-FR'));
  new := jsonb_populate_record(new, jsonb_build_object('ref', public.next_ref(pfx)));
  return new;
end $$;

do $$
declare r record;
begin
  for r in select * from (values
    ('beneficiaries',''),('households','FAM'),('employees','EMP'),('volunteers','VOL'),
    ('projects','PRJ'),('budgets','BUD'),('expenses','DEP'),('transactions','TRX'),
    ('donations','DON'),('partners','PAR'),('agreements','CONV'),('grant_applications','CAND'),
    ('grants','SUB'),('suppliers','FOU'),('purchase_requests','DA'),('purchase_orders','BC'),
    ('inventory_items','ART'),('distributions','DIST'),('form_submissions','FORM'),
    ('documents','DOC'),('reports','RAP'),('meetings','REU'),('decisions','DEC'),
    ('incidents','INC'),('complaints','PLA'),('medical_cases','MED')) as t(tbl, code)
  loop
    execute format('create trigger set_ref before insert on public.%I for each row execute function public.set_ref(%L)', r.tbl, r.code);
  end loop;
end $$;

-- ============================================================ updated_at + journal
create or replace function public.audit_row() returns trigger
language plpgsql security definer set search_path = public as $$
declare rec jsonb := case when TG_OP = 'DELETE' then to_jsonb(old) else to_jsonb(new) end;
begin
  -- le journal conserve qui / quoi / quand, jamais le contenu (pas de données sensibles copiées)
  insert into audit_logs(actor, table_name, record_id, action, branch_id)
  values (auth.uid(), TG_TABLE_NAME, nullif(rec->>'id','')::uuid,
          case when TG_OP = 'UPDATE' and (rec->>'archived_at') is not null
                    and (to_jsonb(old)->>'archived_at') is null then 'ARCHIVE' else TG_OP end,
          nullif(rec->>'branch_id','')::uuid);
  return null;
end $$;

do $$
declare t text;
begin
  for t in select c.table_name from information_schema.columns c
           join information_schema.tables tb on tb.table_name = c.table_name and tb.table_schema = 'public'
           where c.table_schema = 'public' and c.column_name = 'updated_at' and tb.table_type = 'BASE TABLE'
  loop
    execute format('create trigger touch before update on public.%I for each row execute function public.touch_updated_at()', t);
  end loop;
  for t in select tb.table_name from information_schema.tables tb
           where tb.table_schema = 'public' and tb.table_type = 'BASE TABLE'
             and tb.table_name not in ('audit_logs','ref_counters','notifications')
  loop
    execute format('create trigger audit after insert or update or delete on public.%I for each row execute function public.audit_row()', t);
  end loop;
end $$;

-- ============================================================ circuits de validation
-- Dépenses : soumise -> validee/rejetee par une autre personne habilitée ;
-- au-delà de 1 000 € (équivalent), validation réservée à la direction.
create or replace function public.expense_workflow() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if TG_OP = 'INSERT' then
    if auth.uid() is not null then new.requested_by := auth.uid(); end if;
    if new.status not in ('brouillon','soumise') then
      raise exception 'Une dépense est créée en brouillon ou soumise, jamais directement validée.';
    end if;
    new.approved_by := null; new.approved_at := null;
    return new;
  end if;
  if old.status in ('validee','payee') and (new.amount <> old.amount or new.currency <> old.currency
       or new.fx_rate_to_eur <> old.fx_rate_to_eur or new.branch_id <> old.branch_id) then
    raise exception 'Montant verrouillé : la dépense est déjà validée.';
  end if;
  if new.status is distinct from old.status then
    if new.status in ('validee','rejetee') then
      if old.status <> 'soumise' then raise exception 'Seule une dépense soumise peut être validée ou rejetée.'; end if;
      if not public.can_write_branch(new.branch_id, array['branch_manager','accountant']) then
        raise exception 'Validation refusée : rôle responsable d''antenne, comptable ou direction requis.';
      end if;
      if auth.uid() = old.requested_by then
        raise exception 'Séparation des responsabilités : le demandeur ne peut pas valider sa propre dépense.';
      end if;
      if new.status = 'validee' and round(new.amount * new.fx_rate_to_eur, 2) >= 1000 and not public.is_global_writer() then
        raise exception 'Au-delà de 1 000 €, la validation relève de la direction internationale.';
      end if;
      new.approved_by := auth.uid(); new.approved_at := now();
      if new.status = 'rejetee' and coalesce(new.rejection_reason,'') = '' then
        raise exception 'Motif de rejet obligatoire.';
      end if;
    elsif new.status = 'payee' then
      if old.status <> 'validee' then raise exception 'Seule une dépense validée peut être marquée payée.'; end if;
      if not public.can_write_branch(new.branch_id, array['accountant','branch_manager']) then
        raise exception 'Paiement : rôle comptable requis.';
      end if;
    elsif new.status = 'soumise' and old.status not in ('brouillon','rejetee') then
      raise exception 'Transition de statut non autorisée.';
    elsif new.status = 'brouillon' then
      raise exception 'Transition de statut non autorisée.';
    end if;
  else
    new.approved_by := old.approved_by; new.approved_at := old.approved_at;
  end if;
  return new;
end $$;
create trigger expense_workflow before insert or update on public.expenses
  for each row execute function public.expense_workflow();

create or replace function public.purchase_request_workflow() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if TG_OP = 'INSERT' then
    if auth.uid() is not null then new.requested_by := auth.uid(); end if;
    if new.status not in ('brouillon','soumise') then
      raise exception 'Une demande d''achat est créée en brouillon ou soumise.';
    end if;
    new.approved_by := null; new.approved_at := null;
    return new;
  end if;
  if new.status is distinct from old.status then
    if new.status in ('validee','rejetee') then
      if old.status <> 'soumise' then raise exception 'Seule une demande soumise peut être validée ou rejetée.'; end if;
      if not public.can_write_branch(new.branch_id, array['branch_manager','accountant']) then
        raise exception 'Validation refusée : responsable d''antenne, comptable ou direction requis.';
      end if;
      if auth.uid() = old.requested_by then
        raise exception 'Séparation des responsabilités : le demandeur ne peut pas valider sa propre demande.';
      end if;
      new.approved_by := auth.uid(); new.approved_at := now();
    elsif new.status = 'commandee' and old.status <> 'validee' then
      raise exception 'Une demande doit être validée avant commande.';
    end if;
  else
    new.approved_by := old.approved_by; new.approved_at := old.approved_at;
  end if;
  return new;
end $$;
create trigger purchase_request_workflow before insert or update on public.purchase_requests
  for each row execute function public.purchase_request_workflow();

create or replace function public.budget_workflow() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if TG_OP = 'INSERT' then new.validated_by := null; new.validated_at := null; return new; end if;
  if new.status is distinct from old.status and new.status = 'valide' then
    if not public.can_write_branch(new.branch_id, array['branch_manager']) then
      raise exception 'Validation d''un budget : responsable d''antenne ou direction requis.';
    end if;
    if auth.uid() = old.created_by then
      raise exception 'Séparation des responsabilités : l''auteur du budget ne peut pas le valider.';
    end if;
    new.validated_by := auth.uid(); new.validated_at := now();
  elsif new.status is not distinct from old.status then
    new.validated_by := old.validated_by; new.validated_at := old.validated_at;
  end if;
  return new;
end $$;
create trigger budget_workflow before insert or update on public.budgets
  for each row execute function public.budget_workflow();

create or replace function public.form_workflow() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if TG_OP = 'INSERT' then
    if new.status not in ('brouillon','soumis') then raise exception 'Un formulaire est créé en brouillon ou soumis.'; end if;
    if new.status = 'soumis' then new.submitted_by := auth.uid(); new.submitted_at := now(); end if;
    new.reviewed_by := null; new.reviewed_at := null;
    return new;
  end if;
  if old.status = 'valide' and new.data <> old.data then
    raise exception 'Formulaire validé : contenu verrouillé (créer une nouvelle version).';
  end if;
  if new.status is distinct from old.status then
    if new.status = 'soumis' then
      if old.status not in ('brouillon','a_corriger') then raise exception 'Transition non autorisée.'; end if;
      new.submitted_by := auth.uid(); new.submitted_at := now();
    elsif new.status in ('valide','a_corriger') then
      if old.status <> 'soumis' then raise exception 'Seul un formulaire soumis peut être validé ou retourné.'; end if;
      if not public.can_write_branch(new.branch_id, array['branch_manager','department_head','project_coordinator']) then
        raise exception 'Validation refusée : rôle de supervision requis.';
      end if;
      if auth.uid() = old.submitted_by then
        raise exception 'Séparation des responsabilités : la personne qui a soumis ne peut pas valider.';
      end if;
      if new.status = 'a_corriger' and coalesce(new.review_comment,'') = '' then
        raise exception 'Un commentaire est obligatoire pour retourner un formulaire.';
      end if;
      new.reviewed_by := auth.uid(); new.reviewed_at := now();
    elsif new.status = 'archive' and old.status <> 'valide' then
      raise exception 'Seul un formulaire validé peut être archivé.';
    elsif new.status = 'brouillon' then
      raise exception 'Transition non autorisée.';
    end if;
  end if;
  return new;
end $$;
create trigger form_workflow before insert or update on public.form_submissions
  for each row execute function public.form_workflow();

-- ============================================================ stocks cohérents
create or replace function public.apply_stock_movement() returns trigger
language plpgsql security definer set search_path = public as $$
declare item record; delta numeric;
begin
  select * into item from inventory_items where id = new.item_id for update;
  if item.branch_id <> new.branch_id then
    raise exception 'Mouvement incohérent : l''article appartient à une autre antenne.';
  end if;
  delta := case when new.kind in ('entree','ajustement_plus') then new.quantity else -new.quantity end;
  if item.quantity + delta < 0 then
    raise exception 'Stock insuffisant pour « % » : disponible %, demandé %.', item.name, item.quantity, new.quantity;
  end if;
  update inventory_items set quantity = quantity + delta where id = new.item_id;
  return new;
end $$;
create trigger apply_stock_movement before insert on public.stock_movements
  for each row execute function public.apply_stock_movement();

create or replace function public.block_stock_movement_change() returns trigger
language plpgsql as $$
begin
  raise exception 'Un mouvement de stock ne se modifie pas : enregistrer un ajustement.';
end $$;
create trigger block_stock_movement_change before update of quantity, kind, item_id on public.stock_movements
  for each row execute function public.block_stock_movement_change();

-- quantité modifiable uniquement par les mouvements
create or replace function public.guard_inventory_quantity() returns trigger
language plpgsql as $$
begin
  if new.quantity <> old.quantity and pg_trigger_depth() < 2 then
    raise exception 'La quantité en stock change uniquement par un mouvement (entrée, sortie, ajustement).';
  end if;
  return new;
end $$;
create trigger guard_inventory_quantity before update on public.inventory_items
  for each row execute function public.guard_inventory_quantity();

create or replace function public.guard_inventory_insert() returns trigger
language plpgsql as $$
begin
  if new.quantity <> 0 and pg_trigger_depth() < 2 then
    new.quantity := 0;   -- le stock initial s'enregistre par un mouvement « entrée »
  end if;
  return new;
end $$;
create trigger guard_inventory_insert before insert on public.inventory_items
  for each row execute function public.guard_inventory_insert();

create or replace function public.distribution_item_stock() returns trigger
language plpgsql security definer set search_path = public as $$
declare d record;
begin
  select * into d from distributions where id = new.distribution_id;
  if d.status = 'annulee' then raise exception 'Distribution annulée.'; end if;
  if d.branch_id <> new.branch_id then raise exception 'Antenne incohérente.'; end if;
  insert into stock_movements(branch_id, item_id, kind, quantity, reason, source_ref, is_demo)
  values (new.branch_id, new.item_id, 'sortie', new.quantity, 'Distribution', d.ref, new.is_demo);
  return new;
end $$;
create trigger distribution_item_stock after insert on public.distribution_items
  for each row execute function public.distribution_item_stock();

-- ============================================================ droits des personnes
create or replace function public.anonymize_beneficiary(p_id uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_super_admin() then raise exception 'Réservé au super administrateur.'; end if;
  update beneficiaries set first_name = 'ANONYMISÉ', last_name = null, birth_year = null,
    needs = '{}', status = 'anonymise' where id = p_id;
  update consents set given_by = 'ANONYMISÉ', relationship = null where beneficiary_id = p_id;
  insert into audit_logs(actor, table_name, record_id, action) values (auth.uid(), 'beneficiaries', p_id, 'ANONYMIZE');
end $$;

-- ============================================================ gestion des rôles (super admin)
create or replace function public.grant_role(p_email text, p_role text, p_branch_code text default null)
returns uuid language plpgsql security definer set search_path = public as $$
declare uid uuid; bid uuid; rid uuid;
begin
  if not public.is_super_admin() then raise exception 'Réservé au super administrateur.'; end if;
  select id into uid from profiles where lower(email) = lower(p_email);
  if uid is null then raise exception 'Aucun compte pour %. La personne doit d''abord créer son compte.', p_email; end if;
  if p_branch_code is not null and p_branch_code <> '' then
    select id into bid from branches where code = p_branch_code;
    if bid is null then raise exception 'Antenne inconnue : %', p_branch_code; end if;
  end if;
  insert into user_roles(user_id, role_code, branch_id, granted_by) values (uid, p_role, bid, auth.uid())
  returning id into rid;
  insert into notifications(user_id, title, body) values (uid, 'Nouveau rôle attribué', p_role || coalesce(' — ' || p_branch_code, ''));
  return rid;
end $$;

create or replace function public.revoke_role(p_user_role_id uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_super_admin() then raise exception 'Réservé au super administrateur.'; end if;
  if (select user_id from user_roles where id = p_user_role_id) = auth.uid()
     and (select role_code from user_roles where id = p_user_role_id) = 'super_admin' then
    raise exception 'Vous ne pouvez pas retirer votre propre rôle de super administrateur.';
  end if;
  update user_roles set revoked_at = now() where id = p_user_role_id and revoked_at is null;
end $$;

-- ============================================================ statistiques agrégées
-- Données réelles uniquement (is_demo = false), effectifs < 5 masqués.
create or replace function public.public_stats() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'branches', (select count(*) from branches where archived_at is null),
    'projects_active', (select count(*) from projects where status = 'actif' and not is_demo and archived_at is null),
    'beneficiaries', (select case when count(*) < 5 then null else count(*) end from beneficiaries where not is_demo and archived_at is null),
    'distributions_done', (select count(*) from distributions where status = 'realisee' and not is_demo)
  )
$$;

-- tableau de bord interne : compte uniquement ce que l'utilisateur a le droit de lire (RLS)
create or replace function public.my_dashboard() returns jsonb
language sql stable security invoker set search_path = public as $$
  select jsonb_build_object(
    'projects', (select count(*) from projects where archived_at is null),
    'projects_active', (select count(*) from projects where status = 'actif' and archived_at is null),
    'tasks_open', (select count(*) from project_tasks where status <> 'termine' and archived_at is null),
    'tasks_late', (select count(*) from project_tasks where status <> 'termine' and due_date < current_date and archived_at is null),
    'expenses_pending', (select count(*) from expenses where status = 'soumise'),
    'expenses_validated_eur', (select coalesce(sum(amount_eur),0) from expenses where status in ('validee','payee')),
    'budget_planned_eur', (select coalesce(sum(bl.amount_planned),0) from budget_lines bl join budgets b on b.id = bl.budget_id where b.currency = 'EUR' and b.archived_at is null),
    'beneficiaries', (select count(*) from beneficiaries where archived_at is null),
    'households', (select count(*) from households where archived_at is null),
    'stock_alerts', (select count(*) from inventory_items where archived_at is null and (quantity <= min_stock or (expiry_date is not null and expiry_date <= current_date + 30))),
    'forms_to_review', (select count(*) from form_submissions where status = 'soumis'),
    'grant_deadlines', (select count(*) from grant_applications where deadline between current_date and current_date + 30 and status in ('identifie','en_preparation')),
    'partners', (select count(*) from partners where archived_at is null),
    'demo_records', (select count(*) from projects where is_demo)
  )
$$;

-- ============================================================ RLS
do $$
declare t text;
begin
  for t in select tb.table_name from information_schema.tables tb
           where tb.table_schema = 'public' and tb.table_type = 'BASE TABLE'
  loop
    execute format('alter table public.%I enable row level security', t);
  end loop;
end $$;

-- référentiels : lecture membres, écriture direction
do $$
declare t text;
begin
  foreach t in array array['organizations','countries','departments','roles','permissions','programs',
                           'form_templates','document_templates','indicators','retention_rules','branches']
  loop
    execute format('create policy read_members on public.%I for select to authenticated using (public.is_member())', t);
    execute format('create policy write_direction_ins on public.%I for insert to authenticated with check (public.is_global_writer())', t);
    execute format('create policy write_direction_upd on public.%I for update to authenticated using (public.is_global_writer()) with check (public.is_global_writer())', t);
    execute format('create policy delete_admin on public.%I for delete to authenticated using (public.is_super_admin())', t);
  end loop;
end $$;

-- tables par antenne
do $$
declare r record;
begin
  for r in select * from (values
    -- table,            fonction de lecture,      rôles d'écriture
    ('employees',          'can_read_finance',       array['branch_manager']),
    ('volunteers',         'can_read_branch',        array['branch_manager','department_head']),
    ('households',         'can_read_people',        array['branch_manager','department_head','project_coordinator','enumerator']),
    ('beneficiaries',      'can_read_people',        array['branch_manager','department_head','project_coordinator','enumerator']),
    ('consents',           'can_read_people',        array['branch_manager','department_head','project_coordinator','enumerator']),
    ('projects',           'can_read_branch',        array['branch_manager','department_head','project_coordinator']),
    ('project_tasks',      'can_read_branch',        array['branch_manager','department_head','project_coordinator','logistics','accountant']),
    ('project_milestones', 'can_read_branch',        array['branch_manager','department_head','project_coordinator']),
    ('budgets',            'can_read_finance',       array['branch_manager','accountant','project_coordinator']),
    ('budget_lines',       'can_read_finance',       array['branch_manager','accountant','project_coordinator']),
    ('transactions',       'can_read_finance',       array['branch_manager','accountant']),
    ('expenses',           'can_read_finance',       array['branch_manager','accountant','project_coordinator','department_head','logistics']),
    ('donations',          'can_read_finance',       array['branch_manager','accountant']),
    ('agreements',         'can_read_finance',       array['branch_manager','department_head']),
    ('grant_applications', 'can_read_finance',       array['branch_manager','department_head','accountant','project_coordinator']),
    ('grants',             'can_read_finance',       array['branch_manager','accountant']),
    ('suppliers',          'can_read_branch',        array['branch_manager','logistics','accountant']),
    ('purchase_requests',  'can_read_finance',       array['branch_manager','logistics','project_coordinator','department_head','accountant']),
    ('purchase_orders',    'can_read_finance',       array['branch_manager','logistics','accountant']),
    ('warehouses',         'can_read_branch',        array['branch_manager','logistics']),
    ('inventory_items',    'can_read_branch',        array['branch_manager','logistics']),
    ('stock_movements',    'can_read_branch',        array['branch_manager','logistics']),
    ('distributions',      'can_read_branch',        array['branch_manager','logistics','project_coordinator']),
    ('distribution_items', 'can_read_people',        array['branch_manager','logistics','project_coordinator']),
    ('form_submissions',   'can_read_people',        array['branch_manager','department_head','project_coordinator','enumerator']),
    ('documents',          'can_read_branch',        array['branch_manager','department_head','project_coordinator','accountant','logistics']),
    ('reports',            'can_read_branch',        array['branch_manager','department_head','project_coordinator','accountant']),
    ('meetings',           'can_read_branch',        array['branch_manager']),
    ('decisions',          'can_read_branch',        array['branch_manager']),
    ('indicator_results',  'can_read_branch',        array['branch_manager','department_head','project_coordinator']),
    ('medical_cases',      'can_access_medical',     array['medical']),
    ('medical_referrals',  'can_access_medical',     array['medical']),
    ('appointments',       'can_access_medical',     array['medical'])
  ) as t(tbl, readfn, roles)
  loop
    if r.readfn = 'can_access_medical' then
      execute format('create policy sel on public.%I for select to authenticated using (public.can_access_medical(branch_id))', r.tbl);
      execute format('create policy ins on public.%I for insert to authenticated with check (public.can_access_medical(branch_id))', r.tbl);
      execute format('create policy upd on public.%I for update to authenticated using (public.can_access_medical(branch_id)) with check (public.can_access_medical(branch_id))', r.tbl);
    else
      execute format('create policy sel on public.%I for select to authenticated using (public.%I(branch_id))', r.tbl, r.readfn);
      execute format('create policy ins on public.%I for insert to authenticated with check (public.can_write_branch(branch_id, %L::text[]))', r.tbl, r.roles);
      execute format('create policy upd on public.%I for update to authenticated using (public.can_write_branch(branch_id, %L::text[])) with check (public.can_write_branch(branch_id, %L::text[]))', r.tbl, r.roles, r.roles);
    end if;
    execute format('create policy del on public.%I for delete to authenticated using (public.is_super_admin())', r.tbl);
  end loop;
end $$;

-- partenaires : internationaux (branch_id NULL) lisibles par les membres internes
create policy sel on public.partners for select to authenticated
  using ((branch_id is null and public.is_member() and not public.has_role('partner')) or public.can_read_finance(branch_id));
create policy ins on public.partners for insert to authenticated
  with check (case when branch_id is null then public.is_global_writer() or public.has_branch_role(null, array['department_head'])
                   else public.can_write_branch(branch_id, array['branch_manager','department_head']) end);
create policy upd on public.partners for update to authenticated
  using (case when branch_id is null then public.is_global_writer() else public.can_write_branch(branch_id, array['branch_manager','department_head']) end);
create policy del on public.partners for delete to authenticated using (public.is_super_admin());

-- incidents et plaintes : tout membre de l'antenne peut signaler ; lecture confidentielle
do $$
declare t text;
begin
  foreach t in array array['incidents','complaints'] loop
    execute format('create policy sel on public.%I for select to authenticated using (public.can_read_confidential(branch_id) or created_by = auth.uid())', t);
    execute format('create policy ins on public.%I for insert to authenticated with check (public.can_read_branch(branch_id) or public.can_read_confidential(branch_id))', t);
    execute format('create policy upd on public.%I for update to authenticated using (public.can_write_branch(branch_id, array[''branch_manager'']))', t);
    execute format('create policy del on public.%I for delete to authenticated using (public.is_super_admin())', t);
  end loop;
end $$;

-- profils, rôles, notifications, journal
create policy sel on public.profiles for select to authenticated
  using (id = auth.uid() or public.is_global_reader() or public.has_role('branch_manager'));
create policy upd on public.profiles for update to authenticated
  using (id = auth.uid() or public.is_super_admin()) with check (id = auth.uid() or public.is_super_admin());

create policy sel on public.user_roles for select to authenticated
  using (user_id = auth.uid() or public.is_global_reader());
-- écriture uniquement via grant_role / revoke_role (security definer)

create policy sel on public.notifications for select to authenticated using (user_id = auth.uid());
create policy upd on public.notifications for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());

create policy sel on public.audit_logs for select to authenticated using (public.is_global_reader());

-- ref_counters : aucun accès direct (RLS activée, aucune politique)

-- empêcher un utilisateur de désactiver/modifier la colonne is_active d'autrui ou la sienne
create or replace function public.guard_profile() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.is_active is distinct from old.is_active and not public.is_super_admin() then
    raise exception 'Seul le super administrateur peut activer ou désactiver un compte.';
  end if;
  if new.email is distinct from old.email and not public.is_super_admin() then
    new.email := old.email;
  end if;
  return new;
end $$;
create trigger guard_profile before update on public.profiles
  for each row execute function public.guard_profile();

-- fonctions : exécution réservée aux utilisateurs connectés
revoke execute on all functions in schema public from anon, public;
grant execute on function public.public_stats() to anon, authenticated;
grant execute on all functions in schema public to authenticated;
