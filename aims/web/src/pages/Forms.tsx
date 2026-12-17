import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { supabase, humanError } from '../lib/supabase'
import { useSession } from '../lib/session'
import { useI18n, type Lang } from '../lib/i18n'
import { Alert, Badge, Button, Card, DemoTag, fmtDate, inputCls } from '../components/ui'

type Tpl = any
const L = (o: any, lang: Lang) => (o && typeof o === 'object' ? o[lang] || o.fr || '' : o || '')
const CONF: Record<string, string> = { public: 'Public', interne: 'Interne', confidentiel: 'Confidentiel', strict: 'Strictement confidentiel' }

export function FormsLibrary() {
  const [tpls, setTpls] = useState<Tpl[]>([])
  const [subs, setSubs] = useState<any[]>([])
  const [cat, setCat] = useState('')
  const { branchFilter } = useSession()
  useEffect(() => {
    supabase.from('form_templates').select('id,code,title_fr,title_so,title_en,category,version,confidentiality,source').is('archived_at', null).order('code').then(({ data }) => setTpls(data || []))
    let q: any = supabase.from('form_submissions').select('id,ref,status,created_at,is_demo,template:form_templates(code,title_fr)').is('archived_at', null).order('created_at', { ascending: false }).limit(50)
    if (branchFilter) q = q.eq('branch_id', branchFilter)
    q.then(({ data }: any) => setSubs(data || []))
  }, [branchFilter])
  const cats = [...new Set(tpls.map(t => t.category))]
  return <div className="space-y-4">
    <h1 className="text-xl font-bold">Bibliothèque des formulaires</h1>
    <Alert tone="info">{tpls.length} modèle(s) intégré(s) sur un objectif de 220. Nouveaux modèles : ajout dans la table <code>form_templates</code> (moteur configurable), sans modifier le code. Signatures et tampons ne sont jamais apposés automatiquement.</Alert>
    <select className={inputCls + ' max-w-xs'} value={cat} onChange={e => setCat(e.target.value)} aria-label="Catégorie"><option value="">Toutes les catégories</option>{cats.map(c => <option key={c}>{c}</option>)}</select>
    <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
      {tpls.filter(t => !cat || t.category === cat).map(t => <Card key={t.id} title={<span className="text-sm"><span className="font-mono text-brand-700">{t.code}</span> — {t.title_fr}</span>}>
        <p className="text-xs text-slate-500">{t.category} · v{t.version} · {CONF[t.confidentiality]} · langues : FR{t.title_so ? ' · SO' : ''}{t.title_en ? ' · EN' : ''}</p>
        {t.source && <p className="mt-1 text-xs text-slate-500">{t.source}</p>}
        <div className="mt-3 flex flex-wrap gap-2">
          <Link to={`/app/forms/${t.id}/new`} className="rounded-lg bg-brand-700 px-3 py-1.5 text-sm text-white">Remplir en ligne</Link>
          <Link to={`/app/forms/${t.id}/blank`} className="rounded-lg border px-3 py-1.5 text-sm dark:border-slate-600">Vierge A4 / PDF</Link>
        </div>
      </Card>)}
    </div>
    <Card title="Formulaires remplis récents">
      {subs.length === 0 ? <p className="text-sm text-slate-500">Aucun formulaire rempli.</p> :
        <ul className="divide-y text-sm dark:divide-slate-800">{subs.map(s => <li key={s.id} className="flex items-center justify-between gap-2 py-2">
          <Link to={`/app/forms/sub/${s.id}`} className="underline">{s.ref} — {s.template?.title_fr}</Link>
          <span className="flex items-center gap-2">{s.is_demo && <DemoTag />}<Badge value={s.status} /><span className="text-xs text-slate-500">{fmtDate(s.created_at)}</span></span></li>)}</ul>}
    </Card>
  </div>
}

/** Rendu d'un formulaire (saisie ou lecture / impression A4). */
function FormBody({ tpl, lang, data, setData, readOnly, sub }: { tpl: Tpl; lang: Lang; data: any; setData?: (d: any) => void; readOnly?: boolean; sub?: any }) {
  const schema = tpl.schema || { sections: [] }
  const both = lang === 'so'
  const lab = (o: any) => both && o?.so ? <>{o.so}<span className="block text-[11px] text-slate-500">{o.fr}</span></> : L(o, lang)
  return <div className="a4 space-y-4 rounded-xl border bg-white p-5 text-slate-900 dark:border-slate-800">
    <div className="flex items-start justify-between gap-3 border-b pb-3">
      <div className="flex items-center gap-3"><img src="/logo.png" alt="Logo" className="h-14 w-14 object-contain" />
        <div><div className="font-bold">ADESEP INTERNATIONAL</div><div className="text-xs text-slate-600">Département {tpl.department?.code || '—'} · Implantation {sub?.branch?.code || '—'}</div></div></div>
      <div className="text-right text-xs"><div className="font-mono font-bold">{tpl.code} · v{tpl.version}</div><div>Réf. : {sub?.ref || '________________'}</div>
        <div>Date : {sub ? fmtDate(sub.created_at) : '____/____/______'}</div><div className="font-semibold uppercase">{CONF[tpl.confidentiality]}</div></div>
    </div>
    <h2 className="text-lg font-bold">{both ? tpl.title_so || tpl.title_fr : (lang === 'en' && tpl.title_en) || tpl.title_fr}</h2>
    {schema.intro && <p className="text-sm italic">{lab(schema.intro)}</p>}
    {schema.sections.map((s: any, i: number) => <fieldset key={i} className="avoid-break space-y-2">
      <legend className="mb-1 font-semibold text-brand-700">{lab(s.title)}</legend>
      {s.fields.map((f: any) => {
        const v = data?.[f.key]
        const req = f.required ? <span className="text-rose-600"> *</span> : null
        if (readOnly) return <div key={f.key} className="grid grid-cols-1 gap-1 border-b border-dotted border-slate-300 pb-1 text-sm sm:grid-cols-2">
          <div className="text-slate-600">{lab(f.label)}{req}</div>
          <div className="min-h-[1.5rem] font-medium">{f.type === 'checkbox' ? (v ? '☑' : '☐') : f.options ? (f.options.find((o: any) => o.value === v) ? L(f.options.find((o: any) => o.value === v).label, lang) : f.options.map((o: any) => '☐ ' + L(o.label, lang)).join('   ')) : (v ?? '')}</div></div>
        const set = (x: any) => setData!({ ...data, [f.key]: x })
        return <label key={f.key} className="block text-sm"><span className="mb-1 block">{lab(f.label)}{req}</span>
          {f.type === 'textarea' ? <textarea className={inputCls} rows={3} value={v ?? ''} onChange={e => set(e.target.value)} />
            : f.type === 'checkbox' ? <input type="checkbox" className="h-5 w-5" checked={!!v} onChange={e => set(e.target.checked)} />
            : f.type === 'radio' ? <div className="flex flex-wrap gap-4">{f.options.map((o: any) => <label key={o.value} className="flex items-center gap-1"><input type="radio" name={f.key} checked={v === o.value} onChange={() => set(o.value)} />{L(o.label, lang)}</label>)}</div>
            : f.type === 'select' ? <select className={inputCls} value={v ?? ''} onChange={e => set(e.target.value)}><option value="">—</option>{f.options.map((o: any) => <option key={o.value} value={o.value}>{L(o.label, lang)}</option>)}</select>
            : <input className={inputCls} type={f.type === 'number' ? 'number' : f.type === 'date' ? 'date' : f.type === 'email' ? 'email' : 'text'} value={v ?? ''} onChange={e => set(e.target.value)} />}
        </label>
      })}
    </fieldset>)}
    {schema.notice && <p className="rounded bg-slate-50 p-2 text-xs">{lab(schema.notice)}</p>}
    <div className="avoid-break grid grid-cols-1 gap-4 pt-2 sm:grid-cols-3">
      {(schema.signatures || []).map((s: any, i: number) => <div key={i} className="text-xs"><div className="h-16 border-b border-slate-400" /><div className="mt-1">{lab(s)}</div><div className="text-slate-500">Nom, date et signature manuscrite</div></div>)}
    </div>
    <div className="border-t pt-2 text-[10px] text-slate-500">Conservation : {tpl.retention || '—'} · Zone de validation réservée à la personne habilitée (jamais de signature ni de tampon automatique) · Historique : voir journal AIMS.</div>
  </div>
}

async function loadTpl(id: string) {
  const { data } = await supabase.from('form_templates').select('*, department:departments(code)').eq('id', id).single()
  return data
}

export function FormBlank() {
  const { id } = useParams()
  const [tpl, setTpl] = useState<Tpl>(null)
  const { lang } = useI18n()
  const [l, setL] = useState<Lang>(lang)
  useEffect(() => { loadTpl(id!).then(setTpl) }, [id])
  if (!tpl) return <p>Chargement…</p>
  return <div className="space-y-3">
    <div className="flex flex-wrap gap-2 no-print"><Link to="/app/forms" className="underline">← Bibliothèque</Link>
      <select value={l} onChange={e => setL(e.target.value as Lang)} className="rounded border px-2 text-sm dark:bg-slate-800"><option value="fr">Français</option><option value="so">Somali + français</option><option value="en">English</option></select>
      <Button onClick={() => window.print()}>🖨 Imprimer / enregistrer en PDF (A4)</Button></div>
    <FormBody tpl={tpl} lang={l} data={{}} readOnly />
  </div>
}

const draftKey = (id: string) => 'aims.draft.' + id

export function FormFill() {
  const { id } = useParams()
  const nav = useNavigate()
  const { branches, branchFilter } = useSession()
  const { lang } = useI18n()
  const [tpl, setTpl] = useState<Tpl>(null)
  const [l, setL] = useState<Lang>(lang)
  const [branch, setBranch] = useState(branchFilter)
  const [data, setData] = useState<any>({})
  const [err, setErr] = useState('')
  const [online, setOnline] = useState(navigator.onLine)
  useEffect(() => { loadTpl(id!).then(t => { setTpl(t); if (t && !['confidentiel', 'strict'].includes(t.confidentiality)) { const d = localStorage.getItem(draftKey(id!)); if (d) setData(JSON.parse(d)) } }) }, [id])
  useEffect(() => { const on = () => setOnline(true), off = () => setOnline(false); addEventListener('online', on); addEventListener('offline', off); return () => { removeEventListener('online', on); removeEventListener('offline', off) } }, [])
  const sensitive = tpl && ['confidentiel', 'strict'].includes(tpl.confidentiality)
  useEffect(() => { if (tpl && !sensitive) localStorage.setItem(draftKey(id!), JSON.stringify(data)) }, [data])

  async function save(status: 'brouillon' | 'soumis') {
    setErr('')
    if (!branch) { setErr('Choisissez l\'implantation.'); return }
    if (status === 'soumis') {
      const miss = tpl.schema.sections.flatMap((s: any) => s.fields).filter((f: any) => f.required && (data[f.key] === undefined || data[f.key] === '' || data[f.key] === false))
      if (miss.length) { setErr('Champs obligatoires manquants : ' + miss.map((f: any) => f.label.fr).join(', ')); return }
    }
    const { data: row, error } = await supabase.from('form_submissions').insert({ branch_id: branch, template_id: tpl.id, language: l, data, status }).select('id').single()
    if (error) { setErr(humanError(error)); return }
    localStorage.removeItem(draftKey(id!))
    nav('/app/forms/sub/' + row!.id)
  }
  if (!tpl) return <p>Chargement…</p>
  return <div className="space-y-3">
    <Link to="/app/forms" className="underline no-print">← Bibliothèque</Link>
    {!online && <Alert tone="warn">Hors connexion. {sensitive ? 'Ce formulaire est confidentiel : il n\'est pas conservé sur l\'appareil. Pour la collecte de terrain hors connexion, utilisez KoboCollect.' : 'Votre saisie est conservée comme brouillon sur cet appareil et pourra être enregistrée au retour du réseau.'}</Alert>}
    {sensitive && <Alert tone="info">Formulaire {CONF[tpl.confidentiality].toLowerCase()} : aucune copie locale sur l'appareil. Pendant la phase pilote, saisissez uniquement des données fictives.</Alert>}
    {err && <Alert tone="danger">{err}</Alert>}
    <div className="flex flex-wrap gap-2 no-print">
      <select className={inputCls + ' max-w-[14rem]'} value={branch} onChange={e => setBranch(e.target.value)} aria-label="Implantation"><option value="">Implantation…</option>{branches.map(b => <option key={b.id} value={b.id}>{b.code} — {b.name}</option>)}</select>
      <select className={inputCls + ' max-w-[12rem]'} value={l} onChange={e => setL(e.target.value as Lang)} aria-label="Langue"><option value="fr">Français</option><option value="so">Somali + français</option><option value="en">English</option></select>
    </div>
    <FormBody tpl={tpl} lang={l} data={data} setData={setData} />
    <div className="sticky bottom-16 flex gap-2 rounded-xl bg-white/90 p-2 shadow dark:bg-slate-900/90 lg:bottom-2 no-print">
      <Button onClick={() => save('brouillon')} disabled={!online}>Enregistrer le brouillon</Button>
      <Button tone="primary" onClick={() => save('soumis')} disabled={!online}>Soumettre</Button>
    </div>
  </div>
}

export function SubmissionView() {
  const { id } = useParams()
  const [sub, setSub] = useState<any>(null)
  const [edit, setEdit] = useState<any>(null)
  const [err, setErr] = useState(''); const [msg, setMsg] = useState('')
  const { lang } = useI18n()
  const [l, setL] = useState<Lang>(lang)
  async function load() {
    const { data, error } = await supabase.from('form_submissions').select('*, branch:branches(code), template:form_templates(*, department:departments(code))').eq('id', id).single()
    if (error) setErr(humanError(error)); else { setSub(data); setL((data.language as Lang) || 'fr') }
  }
  useEffect(() => { load() }, [id])
  async function update(patch: any, ok: string) {
    setErr('')
    const { error } = await supabase.from('form_submissions').update(patch).eq('id', id)
    if (error) setErr(humanError(error)); else { setMsg(ok); setEdit(null); load() }
  }
  if (err && !sub) return <Alert tone="danger">{err}</Alert>
  if (!sub) return <p>Chargement…</p>
  return <div className="space-y-3">
    <div className="flex flex-wrap items-center gap-2 no-print"><Link to="/app/forms" className="underline">← Bibliothèque</Link><Badge value={sub.status} />{sub.is_demo && <DemoTag />}
      {sub.review_comment && <span className="text-sm text-amber-700">Commentaire : {sub.review_comment}</span>}</div>
    {err && <Alert tone="danger">{err}</Alert>}{msg && <Alert tone="ok">{msg}</Alert>}
    <div className="flex flex-wrap gap-2 no-print">
      <select className="rounded border px-2 text-sm dark:bg-slate-800" value={l} onChange={e => setL(e.target.value as Lang)}><option value="fr">Français</option><option value="so">Somali + français</option><option value="en">English</option></select>
      <Button onClick={() => window.print()}>🖨 Imprimer / PDF A4</Button>
      {['brouillon', 'a_corriger'].includes(sub.status) && !edit && <Button onClick={() => setEdit(sub.data)}>✎ Modifier</Button>}
      {['brouillon', 'a_corriger'].includes(sub.status) && <Button tone="primary" onClick={() => update({ status: 'soumis', ...(edit ? { data: edit } : {}) }, 'Formulaire soumis.')}>Soumettre</Button>}
      {sub.status === 'soumis' && <Button tone="ok" onClick={() => update({ status: 'valide' }, 'Formulaire validé.')}>Valider</Button>}
      {sub.status === 'soumis' && <Button tone="warn" onClick={() => { const c = prompt('Motif du retour pour correction'); if (c) update({ status: 'a_corriger', review_comment: c }, 'Retourné pour correction.') }}>Retourner pour correction</Button>}
      {sub.status === 'valide' && <Button onClick={() => update({ status: 'archive' }, 'Archivé.')}>Archiver</Button>}
      {edit && <Button tone="primary" onClick={() => update({ data: edit }, 'Brouillon enregistré.')}>Enregistrer</Button>}
    </div>
    <FormBody tpl={{ ...sub.template }} lang={l} data={edit || sub.data} setData={edit ? setEdit : undefined} readOnly={!edit} sub={sub} />
    <p className="text-xs text-slate-500 no-print">Soumis le {fmtDate(sub.submitted_at)} · revu le {fmtDate(sub.reviewed_at)} — la personne qui soumet ne peut pas valider (contrôle dans la base).</p>
  </div>
}
