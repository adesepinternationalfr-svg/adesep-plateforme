import { useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { supabase, humanError } from '../lib/supabase'
import { useSession } from '../lib/session'
import { Alert, Button, inputCls } from '../components/ui'

export default function Login() {
  const { session, needsMfa, refresh } = useSession()
  const [mode, setMode] = useState<'in' | 'up' | 'reset'>('in')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [code, setCode] = useState('')
  const [err, setErr] = useState('')
  const [msg, setMsg] = useState('')
  const [busy, setBusy] = useState(false)

  if (session && !needsMfa) return <Navigate to="/app" replace />

  const appUrl = window.location.origin + '/#/app'

  async function submit(e: React.FormEvent) {
    e.preventDefault(); setErr(''); setMsg(''); setBusy(true)
    try {
      if (mode === 'in') {
        const { error } = await supabase.auth.signInWithPassword({ email, password })
        if (error) throw error
      } else if (mode === 'up') {
        if (password.length < 10) throw new Error('Le mot de passe doit contenir au moins 10 caractères.')
        const { error } = await supabase.auth.signUp({ email, password, options: { data: { full_name: name }, emailRedirectTo: appUrl } })
        if (error) throw error
        setMsg('Compte créé. Confirmez votre adresse via l\'email reçu, puis attendez qu\'un administrateur vous attribue un rôle : sans rôle, aucune donnée n\'est visible.')
      } else {
        const { error } = await supabase.auth.resetPasswordForEmail(email, { redirectTo: window.location.origin + '/#/app/profile' })
        if (error) throw error
        setMsg('Si un compte existe pour cette adresse, un email de réinitialisation a été envoyé.')
      }
    } catch (e) { setErr(humanError(e)) }
    setBusy(false)
  }

  async function verifyMfa(e: React.FormEvent) {
    e.preventDefault(); setErr(''); setBusy(true)
    try {
      const { data: f } = await supabase.auth.mfa.listFactors()
      const totp = f?.totp?.find(x => x.status === 'verified')
      if (!totp) throw new Error('Aucun facteur de double authentification vérifié.')
      const { error } = await supabase.auth.mfa.challengeAndVerify({ factorId: totp.id, code })
      if (error) throw error
      await refresh()
    } catch (e) { setErr(humanError(e)) }
    setBusy(false)
  }

  return <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-brand-50 to-white p-4 dark:from-slate-900 dark:to-slate-950">
    <div className="w-full max-w-sm rounded-2xl border border-slate-200 bg-white p-6 shadow-lg dark:border-slate-800 dark:bg-slate-900">
      <div className="mb-4 flex flex-col items-center gap-2 text-center">
        <img src="/logo.png" alt="Logo ADESEP INTERNATIONAL" className="h-16 w-16 object-contain" />
        <h1 className="text-lg font-bold">AIMS — Espace privé</h1>
        <p className="text-xs text-slate-500">ADESEP INTERNATIONAL · version pilote (données fictives)</p>
      </div>
      {err && <div className="mb-3"><Alert tone="danger">{err}</Alert></div>}
      {msg && <div className="mb-3"><Alert tone="ok">{msg}</Alert></div>}
      {session && needsMfa ? <form onSubmit={verifyMfa} className="space-y-3">
        <p className="text-sm">Saisissez le code à 6 chiffres de votre application d'authentification.</p>
        <input className={inputCls} inputMode="numeric" autoComplete="one-time-code" value={code} onChange={e => setCode(e.target.value)} aria-label="Code" />
        <Button tone="primary" type="submit" disabled={busy}>Vérifier</Button>
        <button type="button" className="ml-3 text-xs underline" onClick={() => supabase.auth.signOut()}>Annuler</button>
      </form> : <form onSubmit={submit} className="space-y-3">
        {mode === 'up' && <label className="block text-sm">Nom complet<input className={inputCls} value={name} onChange={e => setName(e.target.value)} required /></label>}
        <label className="block text-sm">Email<input className={inputCls} type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} required /></label>
        {mode !== 'reset' && <label className="block text-sm">Mot de passe<input className={inputCls} type="password" autoComplete={mode === 'up' ? 'new-password' : 'current-password'} value={password} onChange={e => setPassword(e.target.value)} required /></label>}
        <div className="w-full [&>button]:w-full [&>button]:justify-center"><Button tone="primary" type="submit" disabled={busy}>{busy ? '…' : mode === 'in' ? 'Se connecter' : mode === 'up' ? 'Créer mon compte' : 'Envoyer le lien'}</Button></div>
        <div className="flex justify-between text-xs">
          {mode !== 'in' ? <button type="button" className="underline" onClick={() => setMode('in')}>J'ai déjà un compte</button> : <button type="button" className="underline" onClick={() => setMode('up')}>Créer un compte</button>}
          <button type="button" className="underline" onClick={() => setMode('reset')}>Mot de passe oublié</button>
        </div>
      </form>}
      <p className="mt-4 text-center text-xs"><Link to="/" className="underline">← Retour au site public</Link></p>
    </div>
  </div>
}
