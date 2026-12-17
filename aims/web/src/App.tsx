import { HashRouter, Navigate, Route, Routes } from 'react-router-dom'
import type { ReactNode } from 'react'
import { SessionProvider, useSession } from './lib/session'
import { LangProvider } from './lib/i18n'
import Layout from './components/Layout'
import PublicSite from './pages/PublicSite'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import ModulePage from './pages/ModulePage'
import Kanban from './pages/Kanban'
import { FormsLibrary, FormBlank, FormFill, SubmissionView } from './pages/Forms'
import { Admin, Audit, Branches, Calendar, Departments, MapPage, MonthlyReport, Notifications, Profile, Search } from './pages/Other'

function Private({ children }: { children: ReactNode }) {
  const { session, loading, needsMfa, isSuperAdmin } = useSession()
  if (loading) return <div className="p-6 text-slate-500">Chargement…</div>
  if (!session || needsMfa) return <Navigate to="/login" replace />
  return <Layout>{children}</Layout>
}
function AdminOnly({ children }: { children: ReactNode }) {
  const { isSuperAdmin } = useSession()
  return isSuperAdmin ? <>{children}</> : <p>Réservé au super administrateur.</p>
}

export default function App() {
  return <LangProvider><SessionProvider><HashRouter>
    <Routes>
      <Route path="/" element={<PublicSite />} />
      <Route path="/login" element={<Login />} />
      <Route path="/app" element={<Private><Dashboard /></Private>} />
      <Route path="/app/m/:key" element={<Private><ModulePage /></Private>} />
      <Route path="/app/kanban" element={<Private><Kanban /></Private>} />
      <Route path="/app/forms" element={<Private><FormsLibrary /></Private>} />
      <Route path="/app/forms/:id/blank" element={<Private><FormBlank /></Private>} />
      <Route path="/app/forms/:id/new" element={<Private><FormFill /></Private>} />
      <Route path="/app/forms/sub/:id" element={<Private><SubmissionView /></Private>} />
      <Route path="/app/branches" element={<Private><Branches /></Private>} />
      <Route path="/app/departments" element={<Private><Departments /></Private>} />
      <Route path="/app/calendar" element={<Private><Calendar /></Private>} />
      <Route path="/app/reports" element={<Private><MonthlyReport /></Private>} />
      <Route path="/app/map" element={<Private><MapPage /></Private>} />
      <Route path="/app/search" element={<Private><Search /></Private>} />
      <Route path="/app/notifications" element={<Private><Notifications /></Private>} />
      <Route path="/app/audit" element={<Private><Audit /></Private>} />
      <Route path="/app/profile" element={<Private><Profile /></Private>} />
      <Route path="/app/admin" element={<Private><AdminOnly><Admin /></AdminOnly></Private>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  </HashRouter></SessionProvider></LangProvider>
}
