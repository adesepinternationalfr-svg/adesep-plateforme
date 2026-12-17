import { useEffect, useState } from 'react'
import { supabase, humanError } from '../lib/supabase'
import { useSession } from '../lib/session'
import { Alert, Badge, Button, DemoTag, Modal, fmtDate } from '../components/ui'
import { RecordForm } from './ModulePage'
import { moduleByKey } from '../lib/modules'

const COLS: [string, string][] = [['a_faire', 'À faire'], ['en_cours', 'En cours'], ['bloque', 'Bloqué'], ['termine', 'Terminé']]

export default function Kanban() {
  const { branchFilter, branches } = useSession()
  const [tasks, setTasks] = useState<any[]>([])
  const [projects, setProjects] = useState<any[]>([])
  const [project, setProject] = useState('')
  const [view, setView] = useState<'kanban' | 'timeline'>('kanban')
  const [err, setErr] = useState('')
  const [creating, setCreating] = useState(false)
  const m = moduleByKey('tasks')!

  async function load() {
    let q: any = supabase.from('project_tasks').select('*, project:projects(name)').is('archived_at', null).order('due_date', { nullsFirst: false })
    if (branchFilter) q = q.eq('branch_id', branchFilter)
    if (project) q = q.eq('project_id', project)
    const { data, error } = await q
    if (error) setErr(humanError(error)); else setTasks(data || [])
    let p: any = supabase.from('projects').select('id,name,start_date,end_date,progress,status,is_demo,branch_id').is('archived_at', null)
    if (branchFilter) p = p.eq('branch_id', branchFilter)
    setProjects((await p).data || [])
  }
  useEffect(() => { load() }, [branchFilter, project])

  async function move(id: string, status: string) {
    const { error } = await supabase.from('project_tasks').update({ status }).eq('id', id)
    if (error) setErr(humanError(error)); else load()
  }

  const today = new Date().toISOString().slice(0, 10)
  // chronologie : bornes globales des projets
  const dated = projects.filter(p => p.start_date && p.end_date)
  const min = dated.length ? Math.min(...dated.map(p => +new Date(p.start_date))) : 0
  const max = dated.length ? Math.max(...dated.map(p => +new Date(p.end_date))) : 1

  return <div className="space-y-4">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <h1 className="text-xl font-bold">Tâches et projets</h1>
      <div className="flex flex-wrap gap-2">
        <select className="rounded-lg border px-2 py-1 text-sm dark:bg-slate-800" value={project} onChange={e => setProject(e.target.value)} aria-label="Projet">
          <option value="">Tous les projets</option>{projects.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}</select>
        <Button tone={view === 'kanban' ? 'primary' : 'default'} onClick={() => setView('kanban')}>Kanban</Button>
        <Button tone={view === 'timeline' ? 'primary' : 'default'} onClick={() => setView('timeline')}>Chronologie</Button>
        <Button tone="primary" onClick={() => setCreating(true)}>＋ Tâche</Button>
      </div>
    </div>
    {err && <Alert tone="danger">{err}</Alert>}
    {view === 'kanban' ? <div className="grid gap-3 md:grid-cols-4">
      {COLS.map(([k, label]) => <div key={k} className="rounded-xl bg-slate-100 p-2 dark:bg-slate-900"
        onDragOver={e => e.preventDefault()} onDrop={e => move(e.dataTransfer.getData('id'), k)}>
        <div className="mb-2 flex justify-between px-1 text-sm font-semibold">{label}<span className="text-slate-500">{tasks.filter(t => t.status === k).length}</span></div>
        <div className="space-y-2">{tasks.filter(t => t.status === k).map(t => <div key={t.id} draggable onDragStart={e => e.dataTransfer.setData('id', t.id)}
          className="cursor-grab rounded-lg border border-slate-200 bg-white p-2 text-sm shadow-sm dark:border-slate-700 dark:bg-slate-800">
          <div className="font-medium">{t.title} {t.is_demo && <DemoTag />}</div>
          <div className="mt-1 flex flex-wrap items-center gap-1 text-xs text-slate-500">
            <Badge value={t.priority} /><span className="font-mono">{branches.find(b => b.id === t.branch_id)?.code}</span>
            {t.due_date && <span className={t.due_date < today && t.status !== 'termine' ? 'text-rose-600' : ''}>· {fmtDate(t.due_date)}</span>}
          </div>
          {t.project?.name && <div className="mt-1 truncate text-xs text-slate-500">{t.project.name}</div>}
          {/* déplacement au toucher (mobile) */}
          <select className="mt-2 w-full rounded border px-1 py-0.5 text-xs dark:bg-slate-900" value={t.status} onChange={e => move(t.id, e.target.value)} aria-label="Changer le statut">
            {COLS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
        </div>)}</div>
      </div>)}
    </div> : <div className="space-y-2 rounded-xl border bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
      {dated.length === 0 ? <p className="text-sm text-slate-500">Aucun projet daté.</p> : dated.map(p => {
        const l = ((+new Date(p.start_date) - min) / (max - min || 1)) * 100
        const w = Math.max(2, ((+new Date(p.end_date) - +new Date(p.start_date)) / (max - min || 1)) * 100)
        return <div key={p.id} className="text-sm"><div className="flex justify-between"><span>{p.name} {p.is_demo && <DemoTag />}</span><span className="text-xs text-slate-500">{fmtDate(p.start_date)} → {fmtDate(p.end_date)}</span></div>
          <div className="relative mt-1 h-5 rounded bg-slate-100 dark:bg-slate-800"><div className="absolute h-5 rounded bg-brand-500/30" style={{ left: l + '%', width: w + '%' }}><div className="h-5 rounded bg-brand-600" style={{ width: p.progress + '%' }} /></div></div></div>
      })}
    </div>}
    <Modal open={creating} onClose={() => setCreating(false)} title="Nouvelle tâche">
      <RecordForm m={m} initial={project ? { project_id: project } : {}} onCancel={() => setCreating(false)} onSaved={() => { setCreating(false); load() }} />
    </Modal>
  </div>
}
