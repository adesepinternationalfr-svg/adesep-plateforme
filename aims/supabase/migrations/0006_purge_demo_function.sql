-- AIMS — Migration 0006 : fonction de purge des données fictives (à exécuter avant la mise en service réelle).
create or replace function public.purge_demo_data() returns void
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_super_admin() and auth.uid() is not null then raise exception 'Réservé au super administrateur.'; end if;
  delete from distribution_items where is_demo; delete from distributions where is_demo;
  delete from stock_movements where is_demo; delete from inventory_items where is_demo; delete from warehouses where is_demo;
  delete from appointments where is_demo; delete from medical_referrals where is_demo; delete from medical_cases where is_demo;
  delete from consents where is_demo; delete from form_submissions where is_demo;
  delete from beneficiaries where is_demo; delete from households where is_demo;
  delete from transactions where is_demo; delete from expenses where is_demo; delete from budget_lines where is_demo; delete from budgets where is_demo;
  delete from grants where is_demo; delete from grant_applications where is_demo; delete from agreements where is_demo; delete from partners where is_demo;
  delete from purchase_orders where is_demo; delete from purchase_requests where is_demo; delete from suppliers where is_demo;
  delete from project_milestones where is_demo; delete from project_tasks where is_demo; delete from projects where is_demo;
  delete from documents where is_demo; delete from decisions where is_demo; delete from meetings where is_demo;
  delete from reports where is_demo; delete from indicator_results where is_demo; delete from donations where is_demo;
  delete from incidents where is_demo; delete from complaints where is_demo; delete from employees where is_demo; delete from volunteers where is_demo;
end $$;
revoke execute on function public.purge_demo_data() from anon, public;
