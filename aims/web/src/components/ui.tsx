import { useEffect, type ReactNode } from 'react'
import { STATUS_LABELS } from '../lib/modules'

export function Button({ children, onClick, tone = 'default', type = 'button', disabled, small, title }: {
  children: ReactNode; onClick?: () => void; tone?: 'default' | 'primary' | 'ok' | 'warn' | 'danger' | 'ghost'; type?: 'button' | 'submit'; disabled?: boolean; small?: boolean; title?: string
}) {
  const tones: Record<string, string> = {
    default: 'bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 hover:bg-slate-100 dark:hover:bg-slate-700',
    primary: 'bg-brand-700 text-white hover:bg-brand-600',
    ok: 'bg-emerald-600 text-white hover:bg-emerald-500',
    warn: 'bg-amber-500 text-white hover:bg-amber-400',
    danger: 'bg-rose-600 text-white hover:bg-rose-500',
    ghost: 'hover:bg-slate-100 dark:hover:bg-slate-800',
  }
  return <button type={type} title={title} disabled={disabled} onClick={onClick}
    className={`${tones[tone]} ${small ? 'px-2 py-1 text-xs' : 'px-3 py-2 text-sm'} rounded-lg font-medium disabled:opacity-50 inline-flex items-center gap-1 no-print`}>{children}</button>
}

const statusTone = (s: string) =>
  /valid|actif|realis|recu$|termine|signee|partenaire|accepte|execut|officiel|tenue|payee|siege|operationnelle|enregistree/.test(s) ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-300'
  : /rejet|refus|bloque|annul|critique|urgente|abandon/.test(s) ? 'bg-rose-100 text-rose-800 dark:bg-rose-900/40 dark:text-rose-300'
  : /soumis|en_cours|en_validation|promis|en_preparation|en_traitement|haute|elevee|a_corriger/.test(s) ? 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-300'
  : 'bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300'

export function Badge({ value }: { value: string | null | undefined }) {
  if (!value) return null
  return <span className={`inline-block rounded-full px-2 py-0.5 text-xs font-medium ${statusTone(value)}`}>{STATUS_LABELS[value] || value}</span>
}

export function DemoTag() {
  return <span className="inline-block rounded bg-violet-100 px-1.5 py-0.5 text-[10px] font-bold text-violet-800 dark:bg-violet-900/50 dark:text-violet-200">DÉMO</span>
}

export function Card({ title, children, actions }: { title?: ReactNode; children: ReactNode; actions?: ReactNode }) {
  return <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900 print-plain">
    {(title || actions) && <div className="mb-3 flex items-center justify-between gap-2"><h2 className="font-semibold">{title}</h2>{actions}</div>}
    {children}
  </section>
}

export function Stat({ label, value, hint, tone }: { label: string; value: ReactNode; hint?: string; tone?: 'warn' | 'danger' }) {
  const c = tone === 'danger' ? 'text-rose-600' : tone === 'warn' ? 'text-amber-600' : 'text-brand-700 dark:text-brand-100'
  return <div className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
    <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
    <div className={`mt-1 text-2xl font-bold ${c}`}>{value}</div>
    {hint && <div className="mt-1 text-xs text-slate-500">{hint}</div>}
  </div>
}

export function Modal({ open, onClose, title, children, wide }: { open: boolean; onClose: () => void; title: string; children: ReactNode; wide?: boolean }) {
  useEffect(() => {
    const k = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k)
  }, [onClose])
  if (!open) return null
  return <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/40 p-0 sm:items-center sm:p-4" role="dialog" aria-modal="true" aria-label={title}>
    <div className={`max-h-[92vh] w-full overflow-y-auto rounded-t-2xl bg-white p-4 shadow-xl dark:bg-slate-900 sm:rounded-2xl ${wide ? 'sm:max-w-4xl' : 'sm:max-w-2xl'}`}>
      <div className="mb-3 flex items-center justify-between"><h2 className="text-lg font-semibold">{title}</h2>
        <button onClick={onClose} className="rounded-lg px-2 py-1 text-xl hover:bg-slate-100 dark:hover:bg-slate-800" aria-label="Fermer">×</button></div>
      {children}
    </div>
  </div>
}

export function Alert({ tone = 'info', children }: { tone?: 'info' | 'warn' | 'danger' | 'ok'; children: ReactNode }) {
  const c = { info: 'border-sky-300 bg-sky-50 text-sky-900 dark:bg-sky-950 dark:text-sky-100', warn: 'border-amber-300 bg-amber-50 text-amber-900 dark:bg-amber-950 dark:text-amber-100', danger: 'border-rose-300 bg-rose-50 text-rose-900 dark:bg-rose-950 dark:text-rose-100', ok: 'border-emerald-300 bg-emerald-50 text-emerald-900 dark:bg-emerald-950 dark:text-emerald-100' }[tone]
  return <div className={`rounded-lg border px-3 py-2 text-sm ${c}`} role={tone === 'danger' ? 'alert' : undefined}>{children}</div>
}

export const inputCls = 'w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100 dark:border-slate-600 dark:bg-slate-800'

export function Future({ children }: { children: ReactNode }) {
  return <span className="inline-flex items-center gap-1 rounded border border-dashed border-slate-400 px-2 py-0.5 text-xs text-slate-500" title="Fonctionnalité future — non disponible">⏳ {children} (à venir)</span>
}

export const fmtMoney = (n: unknown, cur = 'EUR') => n === null || n === undefined || n === '' ? '' :
  new Intl.NumberFormat('fr-FR', { style: 'currency', currency: ['EUR', 'USD', 'GBP', 'ETB', 'DJF', 'AED', 'SAR'].includes(cur) ? cur : 'EUR', maximumFractionDigits: 2 }).format(Number(n))
export const fmtDate = (d: unknown) => d ? new Date(String(d).length === 10 ? d + 'T00:00:00' : String(d)).toLocaleDateString('fr-FR') : ''
