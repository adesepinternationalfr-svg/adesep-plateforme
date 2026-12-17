import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import type { Session } from '@supabase/supabase-js'
import { supabase } from './supabase'

export type Branch = { id: string; code: string; name: string; status: string; city: string; country_code: string; latitude: number | null; longitude: number | null; legal_registration: string; notes: string | null; region: string | null }
export type UserRole = { id: string; role_code: string; branch_id: string | null; revoked_at: string | null }
export type Profile = { id: string; full_name: string | null; email: string | null; preferred_language: string }

type Ctx = {
  session: Session | null
  loading: boolean
  profile: Profile | null
  roles: UserRole[]
  branches: Branch[]
  needsMfa: boolean
  branchFilter: string            // '' = toutes les antennes autorisées
  setBranchFilter: (id: string) => void
  has: (...codes: string[]) => boolean
  isGlobal: boolean
  isSuperAdmin: boolean
  refresh: () => Promise<void>
}

const SessionCtx = createContext<Ctx>(null as any)
export const useSession = () => useContext(SessionCtx)

export function SessionProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null)
  const [loading, setLoading] = useState(true)
  const [profile, setProfile] = useState<Profile | null>(null)
  const [roles, setRoles] = useState<UserRole[]>([])
  const [branches, setBranches] = useState<Branch[]>([])
  const [needsMfa, setNeedsMfa] = useState(false)
  const [branchFilter, setBF] = useState<string>(() => localStorage.getItem('aims.branch') || '')

  const setBranchFilter = (id: string) => { setBF(id); localStorage.setItem('aims.branch', id) }

  async function load(s: Session | null) {
    setSession(s)
    if (!s) { setProfile(null); setRoles([]); setBranches([]); setNeedsMfa(false); setLoading(false); return }
    const aal = await supabase.auth.mfa.getAuthenticatorAssuranceLevel()
    setNeedsMfa(aal.data?.nextLevel === 'aal2' && aal.data?.currentLevel !== 'aal2')
    const [p, r, b] = await Promise.all([
      supabase.from('profiles').select('id, full_name, email, preferred_language').eq('id', s.user.id).maybeSingle(),
      supabase.from('user_roles').select('id, role_code, branch_id, revoked_at').eq('user_id', s.user.id).is('revoked_at', null),
      supabase.from('branches').select('*').is('archived_at', null).order('code')
    ])
    setProfile(p.data as any)
    setRoles((r.data as any) || [])
    setBranches((b.data as any) || [])
    setLoading(false)
  }

  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => load(data.session))
    const { data: sub } = supabase.auth.onAuthStateChange((_e, s) => { load(s) })
    return () => sub.subscription.unsubscribe()
  }, [])

  const codes = roles.map(r => r.role_code)
  const has = (...c: string[]) => c.some(x => codes.includes(x))
  const value: Ctx = {
    session, loading, profile, roles, branches, needsMfa, branchFilter, setBranchFilter, has,
    isGlobal: has('super_admin', 'direction', 'auditor'),
    isSuperAdmin: has('super_admin'),
    refresh: async () => { const { data } = await supabase.auth.getSession(); await load(data.session) }
  }
  return <SessionCtx.Provider value={value}>{children}</SessionCtx.Provider>
}
