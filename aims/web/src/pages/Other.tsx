import { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { supabase, humanError } from '../lib/supabase'
import { useSession } from '../lib/session'
import { STATUS_LABELS } from '../lib/modules'
import { exportCsv, exportXlsx, stamp } from '../lib/exporters'
import { Alert, Badge, Button, Card, DemoTag, Future, fmtDate, fmtMoney, inputCls } from '../components/ui'

// ------------------------------------------------------------ implantations
export function Branches() {
  const { branches, isGlobal } = useSession()
  const [counts, setCounts] = useState<Record<string, any>>({})
  useEffect(() => {
    branches.forEach(async b => {
      const c = async (t: string) => (await supabase.from(t).select('id', { count: 'exact', head: true }).eq('branch_id', b.id).is('archived_at', null)).count ?? 0
      const [p, t, h, i] = await Promise.all([c('projects'), c('project_tasks'), c('households'), c('inventory_items')])
      setCounts(x => ({ ...x, [b.id]: { p, t, h, i } }))
    })
  }, [branches.length])
  return <div className="space-y-4">
    <div className="flex items-center justify-between"><h1 className="text-xl font-bold">Implantations</h1>{isGlobal && <Link to="/app/m/branches" className="rounded-lg bg-brand-700 px-3 py-2 text-sm text-white">Gérer / ajouter</Link>}</div>
    <Alert tone="info">Statut réel : aucune implantation n'est « enregistrée » sans justificatif officiel. Le siège attend le récépissé de déclaration.</Alert>
    <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">{branches.map(b => <Card key={b.id} title={<span><span className="font-mono text-brand-700">{b.code}</span> — {b.name}</span>} actions={<Badge value={b.status} />}>
      <p className="text-sm">{b.city}{b.region ? ', ' + b.region : ''}</p>
      <p className="mt-1 text-xs text-slate-500">Enregistrement : {b.legal_registration}</p>
      {b.notes && <p className="mt-1 text-xs text-slate-500">{b.notes}</p>}
      {counts[b.id] && <div className="mt-3 grid grid-cols-4 gap-1 text-center text-xs">
        {[['Projets', counts[b.id].p, 'projects'], ['Tâches', counts[b.id].t, 'tasks'], ['Familles', counts[b.id].h, 'households'], ['Articles', counts[b.id].i, 'inventory']].map(([l, n, k]) =>
          <Link key={l as string} to={'/app/m/' + k} className="rounded bg-slate-50 p-1 dark:bg-slate-800"><div className="text-lg font-bold">{n as number}</div>{l}</Link>)}
      </div>}
    </Card>)}</div>
  </div>
}

// ------------------------------------------------------------ organigramme
export function Departments() {
  const [deps, setDeps] = useState<any[]>([])
  const [counts, setCounts] = useState<Record<string, number>>({})
  useEffect(() => {
    supabase.from('departments').select('*').order('sort').then(({ data }) => setDeps(data || []))
    supabase.from('projects').select('department_id').is('archived_at', null).then(({ data }) => {
      const c: Record<string, number> = {}; (data || []).forEach((r: any) => { if (r.department_id) c[r.department_id] = (c[r.department_id] || 0) + 1 }); setCounts(c)
    })
  }, [])
  const poles = [...new Set(deps.map(d => d.pole))].sort()
  return <div className="space-y-4">
    <h1 className="text-xl font-bold">Organigramme fonctionnel — 25 départements</h1>
    <Alert tone="info">Les départements sont des fonctions, pas 25 postes salariés : une même personne peut en assumer plusieurs pendant le démarrage. Les responsables seront nommés après validation (À CONFIRMER).</Alert>
    <div className="flex justify-center"><div className="rounded-xl bg-brand-700 px-6 py-3 text-center text-white"><div className="font-bold">Assemblée générale · Bureau</div><div className="text-xs opacity-80">Direction internationale — Rennes</div></div></div>
    <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">{poles.map(p => <Card key={p} title={p}>
      <ul className="space-y-1 text-sm">{deps.filter(d => d.pole === p).map(d => <li key={d.id} className="flex justify-between gap-2 rounded px-1 hover:bg-slate-50 dark:hover:bg-slate-800">
        <span><span className="font-mono text-xs text-brand-700">{d.code}</span> {d.name_fr}</span><span className="text-xs text-slate-500">{counts[d.id] ? counts[d.id] + ' projet(s)' : 'Responsable : À CONFIRMER'}</span></li>)}</ul>
    </Card>)}</div>
  </div>
}

// ------------------------------------------------------------ échéances (calendrier)
export function Calendar() {
  const { branchFilter } = useSession()
  const [items, setItems] = useState<any[]>([])
  useEffect(() => {
    const from = new Date(Date.now() - 7 * 864e5).toISOString().slice(0, 10), to = new Date(Date.now() + 120 * 864e5).toISOString().slice(0, 10)
    const sc = (q: any) => branchFilter ? q.eq('branch_id', branchFilter) : q
    Promise.all([
      sc(supabase.from('project_tasks').select('id,title,due_date,status,is_demo').gte('due_date', from).lte('due_date', to).neq('status', 'termine').is('archived_at', null)).then(({ data }: any) => (data || []).map((r: any) => ({ d: r.due_date, k: 'Tâche', t: r.title, s: r.status, demo: r.is_demo, to: '/app/kanban' }))),
      sc(supabase.from('project_milestones').select('id,title,due_date,done,is_demo').gte('due_date', from).lte('due_date', to).eq('done', false)).then(({ data }: any) => (data || []).map((r: any) => ({ d: r.due_date, k: 'Jalon', t: r.title, demo: r.is_demo, to: '/app/m/milestones' }))),
      sc(supabase.from('grant_applications').select('id,program_name,deadline,status,is_demo').gte('deadline', from).lte('deadline', to)).then(({ data }: any) => (data || []).map((r: any) => ({ d: r.deadline, k: 'Date limite financement', t: r.program_name, s: r.status, demo: r.is_demo, to: '/app/m/grant-applications' }))),
      sc(supabase.from('meetings').select('id,title,held_on,status,is_demo').gte('held_on', from).lte('held_on', to)).then(({ data }: any) => (data || []).map((r: any) => ({ d: r.held_on, k: 'Réunion', t: r.title, s: r.status, demo: r.is_demo, to: '/app/m/meetings' }))),
      sc(supabase.from('decisions').select('id,title,due_date,status,is_demo').gte('due_date', from).lte('due_date', to).neq('status', 'executee')).then(({ data }: any) => (data || []).map((r: any) => ({ d: r.due_date, k: 'Décision', t: r.title, s: r.status, demo: r.is_demo, to: '/app/m/decisions' }))),
      sc(supabase.from('inventory_items').select('id,name,expiry_date,is_demo').gte('expiry_date', from).lte('expiry_date', to)).then(({ data }: any) => (data || []).map((r: any) => ({ d: r.expiry_date, k: 'Péremption', t: r.name, demo: r.is_demo, to: '/app/m/inventory' }))),
    ]).then(all => setItems(all.flat().filter(i => i.d).sort((a, b) => String(a.d).localeCompare(String(b.d)))))
  }, [branchFilter])
  const today = new Date().toISOString().slice(0, 10)
  const months = [...new Set(items.map(i => i.d.slice(0, 7)))]
  return <div className="space-y-4">
    <h1 className="text-xl font-bold">Calendrier des échéances (120 jours)</h1>
    {items.length === 0 && <p className="text-slate-500">Aucune échéance.</p>}
    {months.map(mo => <Card key={mo} title={new Date(mo + '-01T00:00:00').toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' })}>
      <ul className="divide-y text-sm dark:divide-slate-800">{items.filter(i => i.d.startsWith(mo)).map((i, n) => <li key={n} className="flex items-center gap-3 py-2">
        <span className={`w-20 font-mono text-xs ${i.d < today ? 'text-rose-600' : ''}`}>{fmtDate(i.d)}</span>
        <span className="w-40 text-xs text-slate-500">{i.k}</span><Link to={i.to} className="flex-1 underline">{i.t}</Link>{i.demo && <DemoTag />}{i.s && <Badge value={i.s} />}</li>)}</ul>
    </Card>)}
  </div>
}

// ------------------------------------------------------------ rapport mensuel
export function MonthlyReport() {
  const { branches, branchFilter } = useSession()
  const [month, setMonth] = useState(new Date().toISOString().slice(0, 7))
  const [branch, setBranch] = useState(branchFilter)
  const [r, setR] = useState<any>(null)
  const [err, setErr] = useState(''); const [msg, setMsg] = useState('')
  async function build() {
    setErr(''); setMsg('')
    const start = month + '-01'; const end = new Date(new Date(start).getFullYear(), new Date(start).getMonth() + 1, 0).toISOString().slice(0, 10)
    const sc = (q: any) => branch ? q.eq('branch_id', branch) : q
    const [exp, dist, tasks, hh, mv, forms] = await Promise.all([
      sc(supabase.from('expenses').select('amount_eur,status,is_demo').gte('expense_date', start).lte('expense_date', end)),
      sc(supabase.from('distributions').select('id,title,status,is_demo').gte('distributed_on', start).lte('distributed_on', end)),
      sc(supabase.from('project_tasks').select('status,is_demo').is('archived_at', null)),
      sc(supabase.from('households').select('id,is_demo').gte('created_at', start).lte('created_at', end + 'T23:59:59')),
      sc(supabase.from('stock_movements').select('kind,quantity').gte('moved_on', start).lte('moved_on', end)),
      sc(supabase.from('form_submissions').select('status').gte('created_at', start).lte('created_at', end + 'T23:59:59')),
    ])
    const e = exp.data || []
    setR({ start, end, demo: [...e, ...(dist.data || []), ...(tasks.data || []), ...(hh.data || [])].some((x: any) => x.is_demo),
      expValidated: e.filter((x: any) => ['validee', 'payee'].includes(x.status)).reduce((s: number, x: any) => s + Number(x.amount_eur), 0),
      expPending: e.filter((x: any) => x.status === 'soumise').length,
      distDone: (dist.data || []).filter((x: any) => x.status === 'realisee').length,
      tasksDone: (tasks.data || []).filter((x: any) => x.status === 'termine').length, tasksOpen: (tasks.data || []).filter((x: any) => x.status !== 'termine').length,
      newHouseholds: (hh.data || []).length,
      stockOut: (mv.data || []).filter((x: any) => ['sortie', 'ajustement_moins'].includes(x.kind)).reduce((s: number, x: any) => s + Number(x.quantity), 0),
      stockIn: (mv.data || []).filter((x: any) => ['entree', 'ajustement_plus'].includes(x.kind)).reduce((s: number, x: any) => s + Number(x.quantity), 0),
      forms: (forms.data || []).length, formsValid: (forms.data || []).filter((x: any) => x.status === 'valide').length })
  }
  useEffect(() => { build() }, [month, branch])
  async function save() {
    if (!branch) { setErr('Choisissez une implantation pour enregistrer le rapport.'); return }
    const { error } = await supabase.from('reports').insert({ branch_id: branch, kind: 'mensuel', title: `Rapport mensuel ${branches.find(b => b.id === branch)?.code} ${month}`, period_start: r.start, period_end: r.end, content: r, is_demo: r.demo })
    if (error) setErr(humanError(error)); else setMsg('Rapport enregistré dans le registre des rapports (statut brouillon).')
  }
  const rows = r ? [['Dépenses validées ou payées (EUR)', fmtMoney(r.expValidated)], ['Dépenses en attente de validation', r.expPending], ['Distributions réalisées', r.distDone], ['Familles recensées dans le mois', r.newHouseholds],
    ['Entrées de stock (unités)', r.stockIn], ['Sorties de stock (unités)', r.stockOut], ['Formulaires saisis / validés', `${r.forms} / ${r.formsValid}`], ['Tâches terminées / ouvertes (à date)', `${r.tasksDone} / ${r.tasksOpen}`]] : []
  return <div className="space-y-4">
    <h1 className="text-xl font-bold">Rapport mensuel</h1>
    <div className="flex flex-wrap gap-2 no-print">
      <input type="month" className={inputCls + ' max-w-[11rem]'} value={month} onChange={e => setMonth(e.target.value)} aria-label="Mois" />
      <select className={inputCls + ' max-w-[14rem]'} value={branch} onChange={e => setBranch(e.target.value)} aria-label="Implantation"><option value="">Consolidé (mes implantations)</option>{branches.map(b => <option key={b.id} value={b.id}>{b.code}</option>)}</select>
      <Button onClick={() => window.print()}>🖨 Imprimer / PDF</Button>
      <Button onClick={() => exportXlsx('rapport_' + month, rows.map(([k, v]) => ({ k, v })), [{ key: 'k', label: 'Indicateur' }, { key: 'v', label: 'Valeur' }])}>⇩ Excel</Button>
      <Button onClick={() => exportCsv('rapport_' + month, rows.map(([k, v]) => ({ k, v })), [{ key: 'k', label: 'Indicateur' }, { key: 'v', label: 'Valeur' }])}>⇩ CSV</Button>
      <Button tone="primary" onClick={save}>Enregistrer le rapport</Button>
    </div>
    {err && <Alert tone="danger">{err}</Alert>}{msg && <Alert tone="ok">{msg}</Alert>}
    {r && <Card title={<span>ADESEP INTERNATIONAL — Rapport mensuel {branch ? branches.find(b => b.id === branch)?.name : 'consolidé'} — {new Date(r.start + 'T00:00:00').toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' })}</span>}>
      {r.demo && <div className="mb-3"><Alert tone="warn">Ce rapport contient des données fictives de démonstration.</Alert></div>}
      <table className="w-full text-sm"><tbody>{rows.map(([k, v]) => <tr key={k as string} className="border-b dark:border-slate-800"><td className="py-2">{k}</td><td className="py-2 text-right font-semibold">{v}</td></tr>)}</tbody></table>
      <p className="mt-3 text-xs text-slate-500">Chiffres calculés automatiquement dans la limite de vos habilitations. Aucun nom de bénéficiaire n'apparaît dans ce rapport.</p>
    </Card>}
    <p className="text-sm"><Link to="/app/m/indicator-results" className="underline">Saisir des résultats d'indicateurs MEAL</Link> · <Future>Connexion Power BI via vues anonymisées</Future></p>
  </div>
}

// ------------------------------------------------------------ carte
export function MapPage() {
  const { branches } = useSession()
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!ref.current) return
    const map = L.map(ref.current).setView([10, 30], 3)
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 12, attribution: '© contributeurs OpenStreetMap' }).addTo(map)
    const pts: [number, number][] = []
    branches.filter(b => b.latitude && b.longitude).forEach(b => {
      const p: [number, number] = [Number(b.latitude), Number(b.longitude)]; pts.push(p)
      L.circleMarker(p, { radius: 9, color: b.status === 'siege' ? '#0b5c8e' : b.status === 'projet' ? '#e2a012' : '#059669', weight: 2, fillOpacity: 0.6 })
        .addTo(map).bindPopup(`<b>${b.code}</b> — ${b.name}<br/>${STATUS_LABELS[b.status] || b.status}<br/><small>${b.legal_registration}</small>`)
    })
    if (pts.length > 1) map.fitBounds(pts, { padding: [30, 30] })
    return () => { map.remove() }
  }, [branches.length])
  return <div className="space-y-3">
    <h1 className="text-xl font-bold">Carte des implantations</h1>
    <Alert tone="info">Seules les villes d'implantation sont cartographiées. Les domiciles, familles et enfants ne sont jamais localisés. Bleu : siège · vert : en préparation / opérationnelle · orange : projet.</Alert>
    <div ref={ref} className="h-[60vh] w-full rounded-xl border dark:border-slate-800" role="application" aria-label="Carte" />
    <p className="text-xs text-slate-500"><Future>Couches projets, centres, écoles, entrepôts et zones agrégées</Future></p>
  </div>
}

// ------------------------------------------------------------ recherche globale
export function Search() {
  const [sp, setSp] = useSearchParams()
  const [q, setQ] = useState(sp.get('q') || '')
  const [res, setRes] = useState<any[]>([])
  const targets: [string, string, string, string][] = [
    ['projects', 'name', 'Projet', 'projects'], ['project_tasks', 'title', 'Tâche', 'tasks'], ['beneficiaries', 'first_name', 'Bénéficiaire', 'beneficiaries'],
    ['households', 'head_name', 'Famille', 'households'], ['partners', 'name', 'Partenaire', 'partners'], ['expenses', 'label', 'Dépense', 'expenses'],
    ['documents', 'title', 'Document', 'documents'], ['inventory_items', 'name', 'Article', 'inventory'], ['suppliers', 'name', 'Fournisseur', 'suppliers']]
  async function run(term: string) {
    if (!term.trim()) { setRes([]); return }
    const s = term.replace(/[%,()]/g, ' ').trim()
    const all = await Promise.all(targets.map(async ([t, col, label, key]) => {
      const hasRef = !['project_tasks'].includes(t)
      const { data } = await supabase.from(t).select(`id,${col}${hasRef ? ',ref' : ''},is_demo`).or(`${col}.ilike.%${s}%${hasRef ? `,ref.ilike.%${s}%` : ''}`).is('archived_at', null).limit(10)
      return (data || []).map((d: any) => ({ label, key, title: d[col], ref: d.ref, demo: d.is_demo }))
    }))
    setRes(all.flat())
  }
  useEffect(() => { run(sp.get('q') || '') }, [sp])
  return <div className="space-y-3">
    <h1 className="text-xl font-bold">Recherche globale</h1>
    <form onSubmit={e => { e.preventDefault(); setSp({ q }) }} className="flex gap-2"><input className={inputCls} value={q} onChange={e => setQ(e.target.value)} placeholder="Nom, référence (ex. LAS-2026-000001)…" autoFocus /><Button tone="primary" type="submit">Rechercher</Button></form>
    <p className="text-xs text-slate-500">Résultats limités à vos habilitations.</p>
    <ul className="divide-y rounded-xl border bg-white text-sm dark:divide-slate-800 dark:border-slate-800 dark:bg-slate-900">{res.map((r, i) => <li key={i} className="flex items-center gap-2 p-2">
      <span className="w-24 text-xs text-slate-500">{r.label}</span><Link className="flex-1 underline" to={`/app/m/${r.key}?q=${encodeURIComponent(r.ref || r.title)}`}>{r.ref ? r.ref + ' — ' : ''}{r.title}</Link>{r.demo && <DemoTag />}</li>)}
      {res.length === 0 && <li className="p-3 text-slate-500">Aucun résultat.</li>}</ul>
  </div>
}

// ------------------------------------------------------------ notifications
export function Notifications() {
  const [n, setN] = useState<any[]>([])
  const load = () => supabase.from('notifications').select('*').order('created_at', { ascending: false }).limit(50).then(({ data }) => setN(data || []))
  useEffect(() => { load() }, [])
  return <div className="space-y-3"><div className="flex items-center justify-between"><h1 className="text-xl font-bold">Notifications</h1>
    <Button onClick={async () => { await supabase.from('notifications').update({ read_at: new Date().toISOString() }).is('read_at', null); load() }}>Tout marquer comme lu</Button></div>
    {n.length === 0 ? <p className="text-slate-500">Aucune notification.</p> : <ul className="space-y-2">{n.map(x => <li key={x.id} className={`rounded-lg border p-3 text-sm dark:border-slate-800 ${x.read_at ? 'opacity-60' : 'bg-white dark:bg-slate-900'}`}><b>{x.title}</b> — {x.body} <span className="text-xs text-slate-500">{fmtDate(x.created_at)}</span></li>)}</ul>}
  </div>
}

// ------------------------------------------------------------ journal d'audit
export function Audit() {
  const [rows, setRows] = useState<any[]>([])
  const [err, setErr] = useState('')
  useEffect(() => { supabase.from('audit_logs').select('*').order('at', { ascending: false }).limit(300).then(({ data, error }) => error ? setErr(humanError(error)) : setRows(data || [])) }, [])
  const cols = [{ key: 'at', label: 'Date' }, { key: 'actor', label: 'Utilisateur' }, { key: 'table_name', label: 'Table' }, { key: 'action', label: 'Action' }, { key: 'record_id', label: 'Enregistrement' }]
  return <div className="space-y-3"><div className="flex items-center justify-between"><h1 className="text-xl font-bold">Journal d'audit</h1><Button onClick={() => exportCsv('audit_' + stamp(), rows, cols)}>⇩ CSV</Button></div>
    <p className="text-sm text-slate-500">Qui a fait quoi et quand — le contenu des données n'est jamais copié dans le journal. 300 dernières opérations.</p>
    {err && <Alert tone="danger">{err}</Alert>}
    <div className="overflow-x-auto rounded-xl border bg-white dark:border-slate-800 dark:bg-slate-900"><table className="w-full text-xs"><thead className="bg-slate-50 text-left dark:bg-slate-800"><tr>{cols.map(c => <th key={c.key} className="px-2 py-1">{c.label}</th>)}</tr></thead>
      <tbody>{rows.map(r => <tr key={r.id} className="border-t dark:border-slate-800"><td className="px-2 py-1">{new Date(r.at).toLocaleString('fr-FR')}</td><td className="px-2 py-1 font-mono">{r.actor ? r.actor.slice(0, 8) : 'système'}</td><td className="px-2 py-1">{r.table_name}</td><td className="px-2 py-1">{r.action}</td><td className="px-2 py-1 font-mono">{r.record_id?.slice(0, 8)}</td></tr>)}</tbody></table></div>
  </div>
}

// ------------------------------------------------------------ administration des comptes
export function Admin() {
  const { branches } = useSession()
  const [users, setUsers] = useState<any[]>([])
  const [roles, setRoles] = useState<any[]>([])
  const [ur, setUr] = useState<any[]>([])
  const [f, setF] = useState({ email: '', role: 'branch_manager', branch: '' })
  const [err, setErr] = useState(''); const [msg, setMsg] = useState('')
  async function load() {
    const [u, r, x] = await Promise.all([supabase.from('profiles').select('*').order('created_at'), supabase.from('roles').select('*').order('sort'), supabase.from('user_roles').select('*').is('revoked_at', null)])
    setUsers(u.data || []); setRoles(r.data || []); setUr(x.data || [])
  }
  useEffect(() => { load() }, [])
  async function grant(e: React.FormEvent) {
    e.preventDefault(); setErr(''); setMsg('')
    const { error } = await supabase.rpc('grant_role', { p_email: f.email, p_role: f.role, p_branch_code: f.branch || null })
    if (error) setErr(humanError(error)); else { setMsg('Rôle attribué.'); load() }
  }
  async function revoke(id: string) {
    if (!confirm('Retirer ce rôle ? L\'accès correspondant est coupé immédiatement.')) return
    const { error } = await supabase.rpc('revoke_role', { p_user_role_id: id })
    if (error) setErr(humanError(error)); else { setMsg('Rôle retiré.'); load() }
  }
  async function toggle(u: any) {
    const { error } = await supabase.from('profiles').update({ is_active: !u.is_active }).eq('id', u.id)
    if (error) setErr(humanError(error)); else load()
  }
  return <div className="space-y-4">
    <h1 className="text-xl font-bold">Administration des comptes et des rôles</h1>
    <Alert tone="info">Procédure : la personne crée son compte depuis la page de connexion, puis vous lui attribuez ici un rôle et, sauf rôle global, une implantation. Sans rôle, elle ne voit aucune donnée. Un compte désactivé perd immédiatement tous ses accès.</Alert>
    {err && <Alert tone="danger">{err}</Alert>}{msg && <Alert tone="ok">{msg}</Alert>}
    <Card title="Attribuer un rôle">
      <form onSubmit={grant} className="grid gap-2 sm:grid-cols-4">
        <select className={inputCls} value={f.email} onChange={e => setF({ ...f, email: e.target.value })} required aria-label="Utilisateur"><option value="">Utilisateur…</option>{users.map(u => <option key={u.id} value={u.email}>{u.full_name} ({u.email})</option>)}</select>
        <select className={inputCls} value={f.role} onChange={e => setF({ ...f, role: e.target.value })} aria-label="Rôle">{roles.map(r => <option key={r.code} value={r.code}>{r.label_fr}</option>)}</select>
        <select className={inputCls} value={f.branch} onChange={e => setF({ ...f, branch: e.target.value })} aria-label="Implantation"><option value="">Toutes les implantations</option>{branches.map(b => <option key={b.id} value={b.code}>{b.code}</option>)}</select>
        <Button tone="primary" type="submit">Attribuer</Button>
      </form>
    </Card>
    <Card title="Comptes">
      <ul className="divide-y text-sm dark:divide-slate-800">{users.map(u => <li key={u.id} className="py-2">
        <div className="flex flex-wrap items-center justify-between gap-2"><span><b>{u.full_name}</b> · {u.email} {!u.is_active && <Badge value="suspendu" />}</span><Button small onClick={() => toggle(u)}>{u.is_active ? 'Désactiver' : 'Réactiver'}</Button></div>
        <div className="mt-1 flex flex-wrap gap-1">{ur.filter(r => r.user_id === u.id).map(r => <span key={r.id} className="inline-flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5 text-xs dark:bg-slate-800">
          {roles.find(x => x.code === r.role_code)?.label_fr}{r.branch_id ? ' @ ' + branches.find(b => b.id === r.branch_id)?.code : ' (global)'}
          <button onClick={() => revoke(r.id)} aria-label="Retirer le rôle" className="text-rose-600">×</button></span>)}
          {!ur.some(r => r.user_id === u.id) && <span className="text-xs text-amber-700">Aucun rôle</span>}</div>
      </li>)}</ul>
    </Card>
    <Card title="Données de démonstration"><p className="text-sm text-slate-500">Avant toute utilisation réelle, les données fictives devront être supprimées par la fonction <code>purge_demo_data()</code> (en attente de votre confirmation dans Supabase).</p></Card>
  </div>
}

// ------------------------------------------------------------ mon compte (MFA)
export function Profile() {
  const { profile, refresh, session } = useSession()
  const [name, setName] = useState(profile?.full_name || '')
  const [factors, setFactors] = useState<any[]>([])
  const [enroll, setEnroll] = useState<any>(null)
  const [code, setCode] = useState('')
  const [pwd, setPwd] = useState('')
  const [err, setErr] = useState(''); const [msg, setMsg] = useState('')
  const loadF = () => supabase.auth.mfa.listFactors().then(({ data }) => setFactors(data?.all || []))
  useEffect(() => { loadF() }, [])
  async function saveName() { const { error } = await supabase.from('profiles').update({ full_name: name }).eq('id', profile!.id); error ? setErr(humanError(error)) : (setMsg('Profil mis à jour.'), refresh()) }
  async function startMfa() {
    setErr('')
    for (const f of factors.filter(f => f.status !== 'verified')) await supabase.auth.mfa.unenroll({ factorId: f.id })
    const { data, error } = await supabase.auth.mfa.enroll({ factorType: 'totp', friendlyName: 'AIMS ' + new Date().toISOString().slice(0, 10) })
    if (error) setErr(humanError(error)); else setEnroll(data)
  }
  async function verifyMfa() {
    const { error } = await supabase.auth.mfa.challengeAndVerify({ factorId: enroll.id, code })
    if (error) setErr(humanError(error)); else { setMsg('Double authentification activée.'); setEnroll(null); setCode(''); loadF(); refresh() }
  }
  async function removeMfa(id: string) { if (!confirm('Désactiver la double authentification ?')) return; const { error } = await supabase.auth.mfa.unenroll({ factorId: id }); error ? setErr(humanError(error)) : (setMsg('Facteur supprimé.'), loadF()) }
  async function changePwd() { if (pwd.length < 10) { setErr('10 caractères minimum.'); return } const { error } = await supabase.auth.updateUser({ password: pwd }); error ? setErr(humanError(error)) : (setMsg('Mot de passe modifié.'), setPwd('')) }
  return <div className="max-w-2xl space-y-4">
    <h1 className="text-xl font-bold">Mon compte</h1>
    {err && <Alert tone="danger">{err}</Alert>}{msg && <Alert tone="ok">{msg}</Alert>}
    <Card title="Profil"><div className="flex gap-2"><input className={inputCls} value={name} onChange={e => setName(e.target.value)} aria-label="Nom" /><Button onClick={saveName}>Enregistrer</Button></div><p className="mt-2 text-xs text-slate-500">{session?.user.email}</p></Card>
    <Card title="Double authentification (recommandée, obligatoire pour les rôles sensibles)">
      {factors.filter(f => f.status === 'verified').map(f => <div key={f.id} className="flex items-center justify-between text-sm"><span>✅ {f.friendly_name || 'Application d\'authentification'}</span><Button small tone="danger" onClick={() => removeMfa(f.id)}>Supprimer</Button></div>)}
      {!factors.some(f => f.status === 'verified') && !enroll && <Button tone="primary" onClick={startMfa}>Activer avec une application (Google Authenticator, Aegis…)</Button>}
      {enroll && <div className="space-y-2"><p className="text-sm">Scannez ce QR code avec votre application, puis saisissez le code affiché.</p>
        <img src={enroll.totp.qr_code} alt="QR code de double authentification" className="h-48 w-48 bg-white p-2" />
        <p className="break-all text-xs text-slate-500">Clé manuelle : {enroll.totp.secret}</p>
        <div className="flex gap-2"><input className={inputCls + ' max-w-[10rem]'} inputMode="numeric" value={code} onChange={e => setCode(e.target.value)} aria-label="Code" /><Button tone="primary" onClick={verifyMfa}>Vérifier</Button></div></div>}
    </Card>
    <Card title="Mot de passe"><div className="flex gap-2"><input type="password" className={inputCls} value={pwd} onChange={e => setPwd(e.target.value)} placeholder="Nouveau mot de passe (10 caractères min.)" autoComplete="new-password" /><Button onClick={changePwd}>Modifier</Button></div></Card>
    <Card title="Sessions"><Button onClick={async () => { await supabase.auth.signOut({ scope: 'global' }) }}>Déconnecter tous mes appareils</Button></Card>
  </div>
}
