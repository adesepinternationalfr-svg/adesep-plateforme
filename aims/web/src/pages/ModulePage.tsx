import { useEffect, useMemo, useState } from 'react'
import { useParams, useSearchParams } from 'react-router-dom'
import { supabase, humanError } from '../lib/supabase'
import { moduleByKey, type Field, type Module, type Action } from '../lib/modules'
import { useSession } from '../lib/session'
import { useI18n } from '../lib/i18n'
import { exportCsv, exportXlsx, stamp } from '../lib/exporters'
import { Alert, Badge, Button, Card, DemoTag, Modal, fmtDate, fmtMoney, inputCls } from '../components/ui'

type Row = Record<string, any>
const refAlias = (k: string) => k + '__r'

function selectFor(m: Module) {
  const embeds = m.fields.filter(f => f.type === 'ref' && f.list && f.ref)
    .map(f => `${refAlias(f.key)}:${f.ref!.table}!${f.key}(${f.ref!.label})`)
  return ['*', ...embeds].join(',')
}

export function display(f: Field, r: Row): string {
  const v = r[f.key]
  if (f.type === 'ref') return r[refAlias(f.key)]?.[f.ref!.label] ?? (v ? '…' : '')
  if (f.type === 'bool') return v === true ? 'Oui' : v === false ? 'Non' : ''
  if (f.type === 'date') return fmtDate(v)
  if (f.type === 'datetime') return v ? new Date(v).toLocaleString('fr-FR') : ''
  if (f.type === 'select') return f.options?.find(o => o[0] === String(v))?.[1] ?? (v ?? '')
  if (f.type === 'tags') return Array.isArray(v) ? v.join(', ') : ''
  if (f.type === 'number' && /amount|budget|montant/i.test(f.key)) return fmtMoney(v, f.key === 'amount_eur' ? 'EUR' : r.currency)
  return v ?? ''
}

export default function ModulePage({ moduleKey }: { moduleKey?: string }) {
  const params = useParams()
  const m = moduleByKey(moduleKey || params.key || '')!
  const { branchFilter } = useSession()
  const { t } = useI18n()
  const [sp] = useSearchParams()
  const [rows, setRows] = useState<Row[]>([])
  const [loading, setLoading] = useState(true)
  const [err, setErr] = useState('')
  const [msg, setMsg] = useState('')
  const [q, setQ] = useState(sp.get('q') || '')
  const [status, setStatus] = useState('')
  const [archived, setArchived] = useState(false)
  const [editing, setEditing] = useState<Row | null>(null)
  const [viewing, setViewing] = useState<Row | null>(null)

  async function load() {
    if (!m) return
    setLoading(true); setErr('')
    let qb: any = supabase.from(m.table).select(selectFor(m)).limit(1000)
    if (m.branchScoped && branchFilter) qb = qb.eq('branch_id', branchFilter)
    if (m.fields.some(f => f.key === 'archived_at') || !['departments', 'countries', 'roles'].includes(m.table)) {
      qb = archived ? qb.not('archived_at', 'is', null) : qb.is('archived_at', null)
    }
    if (m.orderBy) qb = qb.order(m.orderBy, { ascending: false, nullsFirst: false })
    const { data, error } = await qb
    if (error) setErr(humanError(error)); else setRows(data || [])
    setLoading(false)
  }
  useEffect(() => { load(); setStatus(''); setMsg('') }, [m?.key, branchFilter, archived])

  const listFields = m?.fields.filter(f => f.list) || []
  const statusField = m?.fields.find(f => f.key === 'status')
  const filtered = useMemo(() => {
    const qq = q.trim().toLowerCase()
    return rows.filter(r => (!status || r.status === status) &&
      (!qq || listFields.some(f => String(display(f, r)).toLowerCase().includes(qq)) || String(r.ref || '').toLowerCase().includes(qq)))
  }, [rows, q, status])

  if (!m) return <Alert tone="danger">Module introuvable.</Alert>

  const exportCols = listFields.map(f => ({ key: f.key, label: f.label }))
  const exportRows = () => filtered.map(r => Object.fromEntries(listFields.map(f => [f.key, display(f, r)])).valueOf() as Row)

  async function runAction(r: Row, a: Action) {
    const patch: Row = { status: a.to }
    if (a.prompt) {
      const v = window.prompt(a.prompt.label)
      if (!v) return
      patch[a.prompt.key] = v
    }
    const { error } = await supabase.from(m.table).update(patch).eq('id', r.id)
    if (error) setErr(humanError(error)); else { setMsg(`${a.label} : effectué.`); setViewing(null); load() }
  }
  async function archive(r: Row) {
    if (!confirm('Archiver cet enregistrement ? Il reste conservé et consultable dans les archives.')) return
    const { error } = await supabase.from(m.table).update({ archived_at: new Date().toISOString() }).eq('id', r.id)
    if (error) setErr(humanError(error)); else { setMsg('Archivé.'); load() }
  }

  return <div className="space-y-4">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <h1 className="text-xl font-bold">{m.title}</h1>
      <div className="flex flex-wrap gap-2">
        {!m.noCreate && !archived && <Button tone="primary" onClick={() => setEditing({})}>＋ {t('new')}</Button>}
        <Button onClick={() => exportCsv(m.key + '_' + stamp(), exportRows(), exportCols)}>⇩ {t('export_csv')}</Button>
        <Button onClick={() => exportXlsx(m.key + '_' + stamp(), exportRows(), exportCols)}>⇩ {t('export_xlsx')}</Button>
        <Button onClick={() => window.print()}>🖨 {t('print')}</Button>
      </div>
    </div>
    {m.banner && <Alert tone="warn">{m.banner}</Alert>}
    {m.hint && <p className="text-sm text-slate-500 no-print">{m.hint}</p>}
    {err && <Alert tone="danger">{err}</Alert>}
    {msg && <Alert tone="ok">{msg}</Alert>}

    <div className="flex flex-wrap gap-2 no-print">
      <input className={inputCls + ' max-w-xs'} placeholder={t('search')} value={q} onChange={e => setQ(e.target.value)} aria-label="Rechercher" />
      {statusField?.options && <select className={inputCls + ' max-w-[12rem]'} value={status} onChange={e => setStatus(e.target.value)} aria-label="Filtrer par statut">
        <option value="">Tous les statuts</option>{statusField.options.map(o => <option key={o[0]} value={o[0]}>{o[1]}</option>)}
      </select>}
      <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={archived} onChange={e => setArchived(e.target.checked)} /> Archives</label>
      <span className="self-center text-sm text-slate-500">{filtered.length} enregistrement(s)</span>
    </div>

    <div className="print-only hidden"><p className="text-sm">ADESEP INTERNATIONAL — AIMS — {m.title} — édité le {new Date().toLocaleString('fr-FR')}</p></div>

    {loading ? <p className="text-slate-500">Chargement…</p> : filtered.length === 0 ? <Card><p className="text-slate-500">Aucun enregistrement visible avec vos habilitations.</p></Card> : <>
      {/* ordinateur */}
      <div className="hidden overflow-x-auto rounded-xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900 md:block print:block">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase text-slate-500 dark:bg-slate-800"><tr>{listFields.map(f => <th key={f.key} className="px-3 py-2">{f.label}</th>)}<th className="no-print" /></tr></thead>
          <tbody>{filtered.map(r => <tr key={r.id || r.code} className="border-t border-slate-100 hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/50">
            {listFields.map((f, i) => <td key={f.key} className="px-3 py-2 align-top">
              {f.key === 'status' || f.key === 'priority' || f.key === 'relationship_status' ? <Badge value={r[f.key]} /> : display(f, r)}
              {i === 0 && r.is_demo && <> <DemoTag /></>}
            </td>)}
            <td className="whitespace-nowrap px-3 py-2 text-right no-print"><Button small tone="ghost" onClick={() => setViewing(r)}>Ouvrir</Button></td>
          </tr>)}</tbody>
        </table>
      </div>
      {/* téléphone */}
      <div className="space-y-2 md:hidden print:hidden">
        {filtered.map(r => <button key={r.id || r.code} onClick={() => setViewing(r)} className="block w-full rounded-xl border border-slate-200 bg-white p-3 text-left dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-start justify-between gap-2"><div className="font-medium">{String(r[m.titleKey] ?? r.ref ?? '')} {r.is_demo && <DemoTag />}</div>{r.status && <Badge value={r.status} />}</div>
          <div className="mt-1 text-xs text-slate-500">{listFields.filter(f => f.key !== m.titleKey && f.key !== 'status').slice(0, 4).map(f => display(f, r)).filter(Boolean).join(' · ')}</div>
        </button>)}
      </div>
    </>}

    <Modal open={!!viewing} onClose={() => setViewing(null)} title={viewing ? String(viewing[m.titleKey] ?? viewing.ref ?? m.title) : ''}>
      {viewing && <div className="space-y-3">
        <dl className="grid grid-cols-1 gap-x-4 gap-y-2 text-sm sm:grid-cols-2">
          {m.fields.map(f => <div key={f.key}><dt className="text-xs text-slate-500">{f.label}</dt><dd className="break-words">{f.type === 'ref' ? <RefLabel f={f} id={viewing[f.key]} /> : String(display(f, viewing)) || '—'}</dd></div>)}
          <div><dt className="text-xs text-slate-500">Créé le</dt><dd>{fmtDate(viewing.created_at)}</dd></div>
          {viewing.is_demo && <div><dt className="text-xs text-slate-500">Nature</dt><dd><DemoTag /> donnée fictive</dd></div>}
        </dl>
        <div className="flex flex-wrap gap-2 border-t pt-3 dark:border-slate-800">
          {m.actions?.filter(a => a.from.includes(viewing.status)).map(a => <Button key={a.label} tone={a.tone || 'default'} onClick={() => runAction(viewing, a)}>{a.label}</Button>)}
          {!m.noEdit && !viewing.archived_at && <Button onClick={() => { setEditing(viewing); setViewing(null) }}>✎ {t('edit')}</Button>}
          {!m.noArchive && !viewing.archived_at && viewing.id && <Button tone="ghost" onClick={() => { archive(viewing); setViewing(null) }}>{t('archive')}</Button>}
        </div>
      </div>}
    </Modal>

    <Modal open={!!editing} onClose={() => setEditing(null)} title={editing?.id ? `${t('edit')} — ${m.title}` : `${t('new')} — ${m.title}`}>
      {editing && <RecordForm m={m} initial={editing} onCancel={() => setEditing(null)} onSaved={() => { setEditing(null); setMsg('Enregistré.'); load() }} />}
    </Modal>
  </div>
}

function RefLabel({ f, id }: { f: Field; id: string | null }) {
  const [label, setLabel] = useState('')
  useEffect(() => {
    if (!id) { setLabel('—'); return }
    supabase.from(f.ref!.table).select(f.ref!.label).eq(f.ref!.value || 'id', id).maybeSingle()
      .then(({ data }: any) => setLabel(data ? String(data[f.ref!.label]) : 'Accès restreint'))
  }, [id])
  return <>{label}</>
}

export function useRefOptions(fields: Field[]) {
  const [opts, setOpts] = useState<Record<string, [string, string][]>>({})
  useEffect(() => {
    fields.filter(f => f.type === 'ref').forEach(async f => {
      const valueCol = f.ref!.value || 'id'
      let qb: any = supabase.from(f.ref!.table).select(`${valueCol}, ${f.ref!.label}`).limit(500).order(f.ref!.label)
      if (!['profiles', 'countries', 'departments'].includes(f.ref!.table)) qb = qb.is('archived_at', null)
      const { data } = await qb
      setOpts(o => ({ ...o, [f.key]: (data || []).map((d: any) => [String(d[valueCol]), String(d[f.ref!.label] ?? '')]) }))
    })
  }, [fields.map(f => f.key).join()])
  return opts
}

export function RecordForm({ m, initial, onSaved, onCancel }: { m: Module; initial: Row; onSaved: () => void; onCancel: () => void }) {
  const { branchFilter, branches } = useSession()
  const { t } = useI18n()
  const editable = m.fields.filter(f => !f.readonly && !(f.key === 'status' && m.actions))
  const opts = useRefOptions(editable)
  const [v, setV] = useState<Row>(() => {
    const base: Row = {}
    m.fields.forEach(f => { base[f.key] = initial[f.key] ?? f.default ?? (f.type === 'tags' ? [] : '') })
    if (!initial.id && m.branchScoped && !base.branch_id) base.branch_id = branchFilter || (branches.length === 1 ? branches[0].id : '')
    return base
  })
  const [err, setErr] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e: React.FormEvent) {
    e.preventDefault(); setErr(''); setBusy(true)
    const payload: Row = {}
    for (const f of editable) {
      let x = v[f.key]
      if (x === '' || x === undefined) x = null
      if (f.type === 'number' && x !== null) x = Number(x)
      if (f.type === 'bool') x = x === true || x === 'true'
      if (f.type === 'tags' && typeof x === 'string') x = x.split(',').map((s: string) => s.trim()).filter(Boolean)
      if (f.type === 'datetime' && x) x = new Date(x).toISOString()
      if (f.required && (x === null || (Array.isArray(x) && !x.length))) { setErr(`Champ obligatoire : ${f.label}`); setBusy(false); return }
      payload[f.key] = x
    }
    const q = initial.id ? supabase.from(m.table).update(payload).eq('id', initial.id) : supabase.from(m.table).insert(payload)
    const { error } = await q
    setBusy(false)
    if (error) setErr(humanError(error)); else onSaved()
  }

  return <form onSubmit={submit} className="space-y-3">
    {err && <Alert tone="danger">{err}</Alert>}
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
      {editable.map(f => <label key={f.key} className={`block text-sm ${f.type === 'textarea' ? 'sm:col-span-2' : ''}`}>
        <span className="mb-1 block font-medium">{f.label}{f.required && <span className="text-rose-600"> *</span>}</span>
        {f.type === 'textarea' ? <textarea className={inputCls} rows={3} value={v[f.key] ?? ''} onChange={e => setV({ ...v, [f.key]: e.target.value })} />
          : f.type === 'select' ? <select className={inputCls} value={v[f.key] ?? ''} onChange={e => setV({ ...v, [f.key]: e.target.value })}><option value="">—</option>{f.options!.map(o => <option key={o[0]} value={o[0]}>{o[1]}</option>)}</select>
          : f.type === 'ref' ? <select className={inputCls} value={v[f.key] ?? ''} onChange={e => setV({ ...v, [f.key]: e.target.value })}><option value="">—</option>{(opts[f.key] || []).map(o => <option key={o[0]} value={o[0]}>{o[1]}</option>)}</select>
          : f.type === 'bool' ? <select className={inputCls} value={String(v[f.key] ?? '')} onChange={e => setV({ ...v, [f.key]: e.target.value === '' ? null : e.target.value === 'true' })}><option value="">—</option><option value="true">Oui</option><option value="false">Non</option></select>
          : f.type === 'tags' ? <input className={inputCls} value={Array.isArray(v[f.key]) ? v[f.key].join(', ') : v[f.key]} onChange={e => setV({ ...v, [f.key]: e.target.value })} placeholder={f.help} />
          : <input className={inputCls} type={f.type === 'number' ? 'number' : f.type === 'date' ? 'date' : f.type === 'datetime' ? 'datetime-local' : f.type === 'email' ? 'email' : f.type === 'url' ? 'url' : 'text'}
              step={f.type === 'number' ? 'any' : undefined} value={f.type === 'datetime' && v[f.key] ? String(v[f.key]).slice(0, 16) : (v[f.key] ?? '')} onChange={e => setV({ ...v, [f.key]: e.target.value })} />}
        {f.help && f.type !== 'tags' && <span className="text-xs text-slate-500">{f.help}</span>}
      </label>)}
    </div>
    <div className="flex justify-end gap-2"><Button onClick={onCancel}>{t('cancel')}</Button><Button tone="primary" type="submit" disabled={busy}>{busy ? '…' : t('save')}</Button></div>
  </form>
}
