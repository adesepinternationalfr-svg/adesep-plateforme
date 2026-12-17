import { useEffect, useState, type ReactNode } from 'react'
import { NavLink, useLocation, useNavigate } from 'react-router-dom'
import { useSession } from '../lib/session'
import { useI18n, type Lang } from '../lib/i18n'
import { MODULES, SECTIONS } from '../lib/modules'
import { supabase } from '../lib/supabase'

const MAIN = [
  { to: '/app', label: 'dashboard', icon: '▦', end: true },
  { to: '/app/kanban', label: 'tasks', icon: '☑' },
  { to: '/app/forms', label: 'forms', icon: '🗎' },
  { to: '/app/branches', label: 'branches', icon: '⌂' },
  { to: '/app/departments', label: 'departments', icon: '⧉' },
  { to: '/app/calendar', label: 'calendar', icon: '🗓' },
  { to: '/app/reports', label: 'reports', icon: '📊' },
  { to: '/app/map', label: 'map', icon: '🗺' },
]

export default function Layout({ children }: { children: ReactNode }) {
  const { profile, roles, branches, branchFilter, setBranchFilter, isSuperAdmin, isGlobal } = useSession()
  const { t, lang, setLang } = useI18n()
  const [open, setOpen] = useState(false)
  const [dark, setDark] = useState(() => localStorage.getItem('aims.dark') === '1')
  const [unread, setUnread] = useState(0)
  const [q, setQ] = useState('')
  const nav = useNavigate()
  const loc = useLocation()

  useEffect(() => { document.documentElement.classList.toggle('dark', dark); localStorage.setItem('aims.dark', dark ? '1' : '0') }, [dark])
  useEffect(() => { setOpen(false) }, [loc.pathname])
  useEffect(() => {
    supabase.from('notifications').select('id', { count: 'exact', head: true }).is('read_at', null).then(({ count }) => setUnread(count || 0))
  }, [loc.pathname])

  const link = (to: string, label: string, icon = '•', end = false) =>
    <NavLink key={to} to={to} end={end} className={({ isActive }) => `flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm ${isActive ? 'bg-brand-700 text-white' : 'hover:bg-slate-100 dark:hover:bg-slate-800'}`}>
      <span aria-hidden className="w-4 text-center">{icon}</span>{label}</NavLink>

  const sidebar = <nav className="space-y-4 p-3" aria-label="Navigation principale">
    <div className="space-y-0.5">{MAIN.map(i => link(i.to, t(i.label), i.icon, i.end))}</div>
    {SECTIONS.map(s => <div key={s.key}>
      <div className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wide text-slate-500">{s.label}</div>
      <div className="space-y-0.5">{MODULES.filter(m => m.section === s.key).map(m => link('/app/m/' + m.key, m.title))}</div>
    </div>)}
    <div>
      <div className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wide text-slate-500">Système</div>
      {link('/app/profile', t('profile'), '👤')}
      {isGlobal && link('/app/audit', 'Journal d\'audit', '🔍')}
      {isSuperAdmin && link('/app/admin', t('admin'), '⚙')}
      {link('/', 'Site public', '🌐')}
    </div>
  </nav>

  return <div className="min-h-screen">
    <div className="bg-violet-700 px-3 py-1 text-center text-xs font-medium text-white no-print">{t('demo_banner')}</div>
    {lang === 'so' && <div className="bg-amber-100 px-3 py-1 text-center text-xs text-amber-900 no-print">{t('so_beta')}</div>}
    <header className="sticky top-0 z-30 flex items-center gap-2 border-b border-slate-200 bg-white/95 px-3 py-2 backdrop-blur dark:border-slate-800 dark:bg-slate-900/95 no-print">
      <button className="rounded-lg p-2 lg:hidden" onClick={() => setOpen(!open)} aria-label="Menu">☰</button>
      <NavLink to="/app" className="flex items-center gap-2"><img src="/logo.png" alt="Logo ADESEP" className="h-8 w-8 object-contain" /><span className="hidden font-bold text-brand-700 dark:text-brand-100 sm:inline">AIMS</span></NavLink>
      <form className="ml-1 hidden flex-1 md:block" onSubmit={e => { e.preventDefault(); if (q.trim()) nav('/app/search?q=' + encodeURIComponent(q.trim())) }}>
        <input value={q} onChange={e => setQ(e.target.value)} placeholder={t('search')} aria-label="Recherche globale" className="w-full max-w-md rounded-lg border border-slate-300 bg-slate-50 px-3 py-1.5 text-sm dark:border-slate-700 dark:bg-slate-800" />
      </form>
      <div className="ml-auto flex items-center gap-1">
        <select value={branchFilter} onChange={e => setBranchFilter(e.target.value)} aria-label="Implantation" className="max-w-[9rem] rounded-lg border border-slate-300 bg-white px-2 py-1 text-xs dark:border-slate-700 dark:bg-slate-800">
          <option value="">{t('all_branches')}</option>{branches.map(b => <option key={b.id} value={b.id}>{b.code}</option>)}
        </select>
        <select value={lang} onChange={e => setLang(e.target.value as Lang)} aria-label="Langue" className="rounded-lg border border-slate-300 bg-white px-1 py-1 text-xs dark:border-slate-700 dark:bg-slate-800">
          <option value="fr">FR</option><option value="en">EN</option><option value="so">SO</option></select>
        <button onClick={() => setDark(!dark)} className="rounded-lg p-2 text-sm" aria-label="Mode clair ou sombre">{dark ? '☀' : '☾'}</button>
        <NavLink to="/app/notifications" className="relative rounded-lg p-2 text-sm" aria-label="Notifications">🔔{unread > 0 && <span className="absolute right-0 top-0 rounded-full bg-rose-600 px-1 text-[10px] text-white">{unread}</span>}</NavLink>
        <button onClick={async () => { await supabase.auth.signOut(); nav('/login') }} className="hidden rounded-lg px-2 py-1 text-xs hover:bg-slate-100 dark:hover:bg-slate-800 sm:block">{t('logout')}</button>
      </div>
    </header>
    <div className="flex">
      <aside className={`fixed inset-y-0 left-0 z-40 w-72 overflow-y-auto border-r border-slate-200 bg-white pt-2 dark:border-slate-800 dark:bg-slate-900 lg:sticky lg:top-[49px] lg:block lg:h-[calc(100vh-49px)] ${open ? 'block' : 'hidden'} no-print`}>
        <div className="border-b border-slate-100 px-4 pb-2 text-xs text-slate-500 dark:border-slate-800">
          <div className="font-medium text-slate-800 dark:text-slate-200">{profile?.full_name || profile?.email}</div>
          <div>{roles.length ? roles.map(r => r.role_code + (r.branch_id ? '@' + (branches.find(b => b.id === r.branch_id)?.code || '') : '')).join(', ') : 'Aucun rôle attribué'}</div>
        </div>
        {sidebar}
      </aside>
      {open && <div className="fixed inset-0 z-30 bg-black/30 lg:hidden" onClick={() => setOpen(false)} />}
      <main className="min-w-0 flex-1 p-3 pb-24 sm:p-6">{children}</main>
    </div>
    {/* barre de navigation mobile */}
    <nav className="fixed inset-x-0 bottom-0 z-30 grid grid-cols-5 border-t border-slate-200 bg-white text-center text-[11px] dark:border-slate-800 dark:bg-slate-900 lg:hidden no-print" aria-label="Navigation mobile">
      {[['/app', '▦', t('dashboard')], ['/app/kanban', '☑', t('tasks')], ['/app/forms', '🗎', t('forms')], ['/app/m/projects', '◆', t('projects')], ['/app/search', '⌕', 'Recherche']].map(([to, ic, l]) =>
        <NavLink key={to} to={to} end={to === '/app'} className={({ isActive }) => `py-2 ${isActive ? 'text-brand-700 font-semibold dark:text-brand-100' : 'text-slate-600 dark:text-slate-400'}`}><div className="text-lg leading-none">{ic}</div>{l}</NavLink>)}
    </nav>
  </div>
}
