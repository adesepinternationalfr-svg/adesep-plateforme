import { createContext, useContext, useState, type ReactNode } from 'react'

export type Lang = 'fr' | 'en' | 'so'

// Les libellés somaliens de l'interface sont une première version : relecture par un locuteur natif requise.
const dict: Record<string, Partial<Record<Lang, string>>> = {
  dashboard: { fr: 'Tableau de bord', en: 'Dashboard', so: 'Shaxda guud' },
  direction: { fr: 'Direction', en: 'Management', so: 'Maamulka' },
  branches: { fr: 'Implantations', en: 'Branches', so: 'Laamaha' },
  departments: { fr: 'Départements', en: 'Departments', so: 'Waaxyaha' },
  projects: { fr: 'Projets', en: 'Projects', so: 'Mashaariicda' },
  tasks: { fr: 'Tâches', en: 'Tasks', so: 'Hawlaha' },
  forms: { fr: 'Formulaires', en: 'Forms', so: 'Foomamka' },
  finance: { fr: 'Finances', en: 'Finance', so: 'Maaliyadda' },
  partners: { fr: 'Partenaires', en: 'Partners', so: 'La-hawlgalayaasha' },
  logistics: { fr: 'Logistique', en: 'Logistics', so: 'Saadka' },
  humanitarian: { fr: 'Humanitaire', en: 'Humanitarian', so: 'Gargaarka' },
  health: { fr: 'Santé (confidentiel)', en: 'Health (confidential)', so: 'Caafimaadka (sir)' },
  quality: { fr: 'Qualité et redevabilité', en: 'Quality & accountability', so: 'Tayada' },
  reports: { fr: 'Rapports', en: 'Reports', so: 'Warbixinnada' },
  map: { fr: 'Carte', en: 'Map', so: 'Khariidadda' },
  calendar: { fr: 'Échéances', en: 'Deadlines', so: 'Wakhtiyada' },
  admin: { fr: 'Administration', en: 'Administration', so: 'Maamul' },
  profile: { fr: 'Mon compte', en: 'My account', so: 'Akoonkayga' },
  logout: { fr: 'Se déconnecter', en: 'Sign out', so: 'Ka bax' },
  login: { fr: 'Se connecter', en: 'Sign in', so: 'Gal' },
  search: { fr: 'Rechercher…', en: 'Search…', so: 'Raadi…' },
  all_branches: { fr: 'Toutes mes implantations', en: 'All my branches', so: 'Dhammaan laamahayga' },
  new: { fr: 'Nouveau', en: 'New', so: 'Cusub' },
  save: { fr: 'Enregistrer', en: 'Save', so: 'Kaydi' },
  cancel: { fr: 'Annuler', en: 'Cancel', so: 'Jooji' },
  edit: { fr: 'Modifier', en: 'Edit', so: 'Wax ka beddel' },
  archive: { fr: 'Archiver', en: 'Archive', so: 'Kaydso' },
  print: { fr: 'Imprimer / PDF', en: 'Print / PDF', so: 'Daabac / PDF' },
  export_csv: { fr: 'CSV', en: 'CSV', so: 'CSV' },
  export_xlsx: { fr: 'Excel', en: 'Excel', so: 'Excel' },
  demo_banner: { fr: 'VERSION PILOTE — données exclusivement fictives. Ne saisissez aucune donnée réelle.', en: 'PILOT VERSION — fictitious data only. Do not enter real data.', so: 'NOOCA TIJAABADA — xog been abuur ah oo keliya. Ha gelin xog dhab ah.' },
  so_beta: { fr: '', en: '', so: 'Turjumaadda Soomaaliga waa nooc hore — waxay u baahan tahay dib-u-eegis.' },
}

const LangCtx = createContext<{ lang: Lang; setLang: (l: Lang) => void; t: (k: string) => string; pick: (o: any) => string }>(null as any)
export const useI18n = () => useContext(LangCtx)

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setL] = useState<Lang>(() => (localStorage.getItem('aims.lang') as Lang) || 'fr')
  const setLang = (l: Lang) => { setL(l); localStorage.setItem('aims.lang', l); document.documentElement.lang = l }
  const t = (k: string) => dict[k]?.[lang] || dict[k]?.fr || k
  // choisit la traduction d'un objet {fr, en, so} avec repli sur le français
  const pick = (o: any) => (o && typeof o === 'object' ? (o[lang] || o.fr || '') : (o ?? ''))
  return <LangCtx.Provider value={{ lang, setLang, t, pick }}>{children}</LangCtx.Provider>
}
