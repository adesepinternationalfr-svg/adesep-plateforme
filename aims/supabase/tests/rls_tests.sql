-- AIMS — Tests de cloisonnement et de circuits (exécutés dans Supabase, résultats dans docs/RAPPORT_TESTS.md).
-- Comptes de test SANS mot de passe (connexion impossible), domaine réservé example.invalid.
-- Chaque test simule un utilisateur via request.jwt.claims puis vérifie ce que la base autorise.

-- 1. comptes de test
insert into auth.users (id, instance_id, aud, role, email, raw_user_meta_data, email_confirmed_at, created_at, updated_at)
values
 ('00000000-0000-4000-8000-00000000a001','00000000-0000-0000-0000-000000000000','authenticated','authenticated','test.las.manager@example.invalid','{"full_name":"TEST Responsable LAS"}',now(),now(),now()),
 ('00000000-0000-4000-8000-00000000a002','00000000-0000-0000-0000-000000000000','authenticated','authenticated','test.awd.enqueteur@example.invalid','{"full_name":"TEST Enquêteur AWD"}',now(),now(),now()),
 ('00000000-0000-4000-8000-00000000a003','00000000-0000-0000-0000-000000000000','authenticated','authenticated','test.partenaire@example.invalid','{"full_name":"TEST Partenaire externe"}',now(),now(),now()),
 ('00000000-0000-4000-8000-00000000a004','00000000-0000-0000-0000-000000000000','authenticated','authenticated','test.las.comptable@example.invalid','{"full_name":"TEST Comptable LAS"}',now(),now(),now()),
 ('00000000-0000-4000-8000-00000000a005','00000000-0000-0000-0000-000000000000','authenticated','authenticated','test.sansrole@example.invalid','{"full_name":"TEST Sans rôle"}',now(),now(),now())
on conflict (id) do nothing;

insert into user_roles(user_id, role_code, branch_id) values
 ('00000000-0000-4000-8000-00000000a001','branch_manager',(select id from branches where code='LAS')),
 ('00000000-0000-4000-8000-00000000a002','enumerator',(select id from branches where code='AWD')),
 ('00000000-0000-4000-8000-00000000a003','partner',null),
 ('00000000-0000-4000-8000-00000000a004','accountant',(select id from branches where code='LAS'))
on conflict do nothing;

-- 2. fonction de test : exécute une requête en tant qu'utilisateur simulé
create or replace function public._test_as(p_uid uuid, p_sql text) returns text
language plpgsql as $$
declare r text;
begin
  perform set_config('request.jwt.claims', json_build_object('sub', p_uid, 'role', 'authenticated')::text, true);
  perform set_config('role', 'authenticated', true);
  begin
    execute p_sql into r;
  exception when others then r := 'REFUSÉ: ' || sqlerrm;
  end;
  execute 'reset role';
  return r;
end $$;
revoke execute on function public._test_as(uuid, text) from public, anon, authenticated;

-- 3. batterie de tests : voir docs/RAPPORT_TESTS.md (T01 à T31) pour les requêtes et les résultats obtenus le 17/12/2026.
