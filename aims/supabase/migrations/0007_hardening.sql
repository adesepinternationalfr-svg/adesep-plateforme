-- AIMS — Migration 0007 : durcissement après l'analyse de sécurité Supabase (advisors).
revoke execute on function public.next_ref(text), public.set_ref(), public.audit_row(), public.expense_workflow(), public.purchase_request_workflow(),
  public.budget_workflow(), public.form_workflow(), public.apply_stock_movement(), public.distribution_item_stock(), public.handle_new_user(), public.guard_profile(),
  public.touch_updated_at(), public.block_stock_movement_change(), public.guard_inventory_quantity(), public.guard_inventory_insert() from authenticated, anon, public;
alter function public.touch_updated_at() set search_path = public;
alter function public.block_stock_movement_change() set search_path = public;
alter function public.guard_inventory_quantity() set search_path = public;
alter function public.guard_inventory_insert() set search_path = public;
