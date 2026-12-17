import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { supabase } from '../lib/supabase'
import { useSession } from '../lib/session'
import { Alert, Badge, Card, DemoTag, Stat, fmtDate, fmtMoney } from '../components/ui'

export default function Dashboard() {
  const { roles, profile, branchFilter, branches } = useSession()
  const [d, setD] = useState<any>(null)
  const [late, setLate] = useState<any[]>([])
  const [pending, setPending] = useState<any[]>([])
  const [stock, setStock] = useState<any[]>([])
  const [deadlines, setDeadlines] = useState<any[]>([])
  const [byStatus, setByStatus] = useState<Record<string, number>>({})
  const [byBranch, setByBranch] = useState<Record<string, number>>({})

  useEffect(() => {
    if (!roles.length) return
    const today = new Date().toISOString().slice(0, 10)
    const scope = (q: any) => branchFilter ? q.eq('branch_id', branchFilter) : q
    supabase.rpc('my_dashboard').then(({ data }) => setD(data))
    scope(supabase.from('project_tasks').select('id,title,due_date,priority,status,is_demo,branch_id').neq('status', 'termine').lt('due_date', today).is('archived_at', null).order('due_date').limit(8)).then(({ data }: any) => setLate(data || []))
    scope(supabase.from('expenses').select('id,ref,label,amount,currency,status,is_demo').eq('status', 'soumise').limit(8)).then(({ data }: any) => setPending(data || []))
    scope(supabase.from('inventory_items').select('id,name,quantity,min_stock,expiry_date,unit,is_demo').is('archived_at', null)).then(({ data }: any) => {
      const lim = new Date(Date.now() + 30 * 864e5).toISOString().slice(0, 10)
      setStock((data || []).filter((i: any) => Number(i.quantity) <= Number(i.min_stock) || (i.expiry_date && i.expiry_date <= lim)))
    })
    scope(supabase.from('grant_applications').select('id,program_name,deadline,status,is_demo').gte('deadline', today).in('status', ['identifie', 'en_preparation']).order('deadline').limit(5)).then(({ data }: any) => setDeadlines(data || []))
    scope(supabase.from('project_tasks').select('status,branch_id').is('archived_at', null)).then(({ data }: any) => {
      const s: Record<string, number> = {}; const b: Record<string, number> = {}
      ;(data || []).forEach((r: any) => { s[r.status] = (s[r.status] || 0) + 1; const c = branches.find(x => x.id === r.branch_id)?.code || '?'; b[c] = (b[c] || 0) + 1 })
      setByStatus(s); setByBranch(b)
    })
  }, [roles.length, branchFilter])

  if (!roles.length) return <div className="space-y-4">
    <h1 className="text-xl font-bold">Bienvenue {profile?.full_name || ''}</h1>
    <Alert tone="warn">Votre compte est créé mais aucun rôle ne vous est encore attribué. Un super administrateur doit vous attribuer un rôle et une implantation : en attendant, aucune donnée n'est visible (sécurité appliquée par la base de données).</Alert>
  </div>

  const max = Math.max(1, ...Object.values(byStatus))
  const maxB = Math.max(1, ...Object.values(byBranch))
  return <div className="space-y-5">
    <div className="flex flex-wrap items-end justify-between gap-2">
      <div><h1 className="text-xl font-bold">Tableau de bord</h1><p className="text-sm text-slate-500">Vue limitée à vos habilitations{branchFilter ? ' — ' + branches.find(b => b.id === branchFilter)?.name : ''}</p></div>
      {d?.demo_records > 0 && <Alert tone="warn">Les chiffres ci-dessous incluent des <b>données fictives de démonstration</b> ; ce ne sont pas des résultats réels.</Alert>}
    </div>
    {d && <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
      <Stat label="Projets actifs" value={`${d.projects_active} / ${d.projects}`} />
      <Stat label="Tâches ouvertes" value={d.tasks_open} hint={`${d.tasks_late} en retard`} tone={d.tasks_late ? 'warn' : undefined} />
      <Stat label="Dépenses à valider" value={d.expenses_pending} tone={d.expenses_pending ? 'warn' : undefined} />
      <Stat label="Dépenses validées (EUR)" value={fmtMoney(d.expenses_validated_eur)} />
      <Stat label="Familles / bénéficiaires" value={`${d.households} / ${d.beneficiaries}`} />
      <Stat label="Alertes de stock" value={d.stock_alerts} tone={d.stock_alerts ? 'danger' : undefined} />
      <Stat label="Formulaires à valider" value={d.forms_to_review} />
      <Stat label="Échéances financement (30 j)" value={d.grant_deadlines} />
    </div>}

    <div className="grid gap-4 lg:grid-cols-2">
      <Card title="Tâches par statut">
        {Object.keys(byStatus).length === 0 ? <p className="text-sm text-slate-500">Aucune tâche.</p> :
          <div className="space-y-2">{Object.entries(byStatus).map(([k, v]) => <div key={k} className="flex items-center gap-2 text-sm">
            <span className="w-24"><Badge value={k} /></span>
            <div className="h-4 flex-1 rounded bg-slate-100 dark:bg-slate-800"><div className="h-4 rounded bg-brand-500" style={{ width: `${(v / max) * 100}%` }} /></div><span className="w-6 text-right">{v}</span></div>)}</div>}
      </Card>
      <Card title="Tâches par implantation">
        {Object.keys(byBranch).length === 0 ? <p className="text-sm text-slate-500">Aucune tâche.</p> :
          <div className="space-y-2">{Object.entries(byBranch).map(([k, v]) => <div key={k} className="flex items-center gap-2 text-sm">
            <span className="w-24 font-mono text-xs">{k}</span>
            <div className="h-4 flex-1 rounded bg-slate-100 dark:bg-slate-800"><div className="h-4 rounded bg-accent" style={{ width: `${(v / maxB) * 100}%` }} /></div><span className="w-6 text-right">{v}</span></div>)}</div>}
      </Card>
      <Card title="Tâches en retard" actions={<Link className="text-sm text-brand-600 underline" to="/app/kanban">Kanban</Link>}>
        {late.length === 0 ? <p className="text-sm text-slate-500">Aucune tâche en retard.</p> : <ul className="divide-y text-sm dark:divide-slate-800">{late.map(t => <li key={t.id} className="flex justify-between gap-2 py-2"><span>{t.title} {t.is_demo && <DemoTag />}</span><span className="whitespace-nowrap text-rose-600">{fmtDate(t.due_date)}</span></li>)}</ul>}
      </Card>
      <Card title="Dépenses soumises à validation" actions={<Link className="text-sm text-brand-600 underline" to="/app/m/expenses">Ouvrir</Link>}>
        {pending.length === 0 ? <p className="text-sm text-slate-500">Rien à valider.</p> : <ul className="divide-y text-sm dark:divide-slate-800">{pending.map(e => <li key={e.id} className="flex justify-between gap-2 py-2"><span>{e.ref} — {e.label} {e.is_demo && <DemoTag />}</span><span className="whitespace-nowrap">{fmtMoney(e.amount, e.currency)}</span></li>)}</ul>}
      </Card>
      <Card title="Alertes de stock (minimum ou péremption < 30 j)" actions={<Link className="text-sm text-brand-600 underline" to="/app/m/inventory">Stocks</Link>}>
        {stock.length === 0 ? <p className="text-sm text-slate-500">Aucune alerte.</p> : <ul className="divide-y text-sm dark:divide-slate-800">{stock.map(i => <li key={i.id} className="flex justify-between gap-2 py-2"><span>{i.name} {i.is_demo && <DemoTag />}</span><span className="whitespace-nowrap text-amber-700">{i.quantity} {i.unit}{i.expiry_date ? ' · périme le ' + fmtDate(i.expiry_date) : ''}</span></li>)}</ul>}
      </Card>
      <Card title="Prochaines dates limites de financement" actions={<Link className="text-sm text-brand-600 underline" to="/app/m/grant-applications">CRM</Link>}>
        {deadlines.length === 0 ? <p className="text-sm text-slate-500">Aucune échéance.</p> : <ul className="divide-y text-sm dark:divide-slate-800">{deadlines.map(g => <li key={g.id} className="flex justify-between gap-2 py-2"><span>{g.program_name} {g.is_demo && <DemoTag />}</span><span className="whitespace-nowrap">{fmtDate(g.deadline)}</span></li>)}</ul>}
      </Card>
    </div>
  </div>
}
