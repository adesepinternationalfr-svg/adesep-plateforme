import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { supabase } from '../lib/supabase'
import { useI18n, type Lang } from '../lib/i18n'

// Portail public : informations institutionnelles vérifiées uniquement. Aucune donnée interne, aucune statistique fictive.
const nav = [['presentation', 'Présentation'], ['gouvernance', 'Gouvernance'], ['programmes', 'Programmes'], ['antennes', 'Implantations'],
  ['actualites', 'Actualités'], ['partenaires', 'Partenaires'], ['dons', 'Dons'], ['rapports', 'Rapports'], ['engagement', 'Bénévolat et recrutement'], ['contact', 'Contact']]

const programs = [
  ['Mère, Enfant et Handicap', 'Projet pilote à Laascaanood : recensement de familles avec consentement parental, besoins en couches, alimentation et mobilité. En phase d\'étude.'],
  ['Centres pour enfants handicapés', 'Études de faisabilité pour Borama et Laascaanood. Aucun terrain n\'est considéré comme disponible avant vérification des documents fonciers.'],
  ['Coordination de soins à l\'international', 'Accompagnement de dossiers individuels vers des soins spécialisés, dans le strict respect de la confidentialité. Aucune information personnelle n\'est publiée.'],
  ['Éducation et alphabétisation', 'Programme à définir, conformément aux statuts (article 2).'],
  ['Autonomie économique des femmes', 'Programme à définir, conformément aux statuts (article 2).'],
]

const branches = [
  ['Rennes (France)', 'Siège statutaire — déclaration en préfecture transmise le 15/12/2026, récépissé en attente'],
  ['Borama — Awdal', 'Antenne en préparation'],
  ['Laascaanood', 'Projet d\'implantation'],
  ['Jijiga — Fafan', 'Projet d\'implantation'],
  ['Dire Dawa', 'Projet d\'implantation'],
  ['Djibouti', 'Projet d\'implantation'],
]

export default function PublicSite() {
  const { lang, setLang } = useI18n()
  const [stats, setStats] = useState<any>(null)
  useEffect(() => { supabase.rpc('public_stats').then(({ data }) => setStats(data)) }, [])
  const sec = 'scroll-mt-20 border-t border-slate-200 py-10 dark:border-slate-800'

  return <div className="min-h-screen bg-white dark:bg-slate-950">
    <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur dark:border-slate-800 dark:bg-slate-950/95">
      <div className="mx-auto flex max-w-6xl items-center gap-3 px-4 py-2">
        <img src="/logo.png" alt="Logo ADESEP INTERNATIONAL" className="h-10 w-10 object-contain" />
        <div className="font-bold leading-tight text-brand-700 dark:text-brand-100">ADESEP<br /><span className="text-xs font-medium">INTERNATIONAL</span></div>
        <nav className="ml-6 hidden gap-4 text-sm lg:flex">{nav.slice(0, 6).map(([id, l]) => <a key={id} href={`#/?s=${id}`} onClick={e => { e.preventDefault(); document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' }) }} className="hover:text-brand-600">{l}</a>)}</nav>
        <div className="ml-auto flex items-center gap-2">
          <select value={lang} onChange={e => setLang(e.target.value as Lang)} className="rounded border px-1 py-1 text-xs dark:bg-slate-900" aria-label="Langue"><option value="fr">FR</option><option value="en">EN</option><option value="so">SO</option></select>
          <Link to="/login" className="rounded-lg bg-brand-700 px-3 py-2 text-sm font-medium text-white hover:bg-brand-600">Espace privé</Link>
        </div>
      </div>
    </header>
    {lang !== 'fr' && <div className="bg-amber-50 py-1 text-center text-xs text-amber-900">Contenu public disponible en français ; traductions anglaise et somalienne en préparation.</div>}

    <section className="bg-gradient-to-br from-brand-700 to-brand-900 py-16 text-white">
      <div className="mx-auto max-w-6xl px-4">
        <p className="text-sm uppercase tracking-widest opacity-80">Association loi 1901 — Rennes</p>
        <h1 className="mt-2 max-w-3xl text-3xl font-bold sm:text-4xl">Solidarité franco-somalienne pour l'éducation, la santé maternelle et infantile et l'inclusion des personnes handicapées</h1>
        <p className="mt-4 max-w-2xl opacity-90">ADESEP INTERNATIONAL agit entre la France et l'Afrique de l'Est, conformément à ses statuts du 11 juillet 2026.</p>
        <div className="mt-6 flex flex-wrap gap-3">
          <a href="#" onClick={e => { e.preventDefault(); document.getElementById('programmes')?.scrollIntoView({ behavior: 'smooth' }) }} className="rounded-lg bg-white px-4 py-2 font-medium text-brand-700">Nos programmes</a>
          <a href="#" onClick={e => { e.preventDefault(); document.getElementById('dons')?.scrollIntoView({ behavior: 'smooth' }) }} className="rounded-lg border border-white/60 px-4 py-2 font-medium">Soutenir</a>
        </div>
      </div>
    </section>

    <main className="mx-auto max-w-6xl px-4">
      <section id="presentation" className={sec}><h2 className="text-2xl font-bold">Présentation</h2>
        <p className="mt-3 max-w-3xl">L'association, dont le siège est à Rennes, porte des actions d'éducation et d'alphabétisation, de santé maternelle, infantile et communautaire, d'autonomisation économique, de défense des droits et d'inclusion des personnes handicapées, et de coopération entre la France et l'Afrique de l'Est (statuts, article 2).</p></section>
      <section id="gouvernance" className={sec}><h2 className="text-2xl font-bold">Gouvernance</h2>
        <p className="mt-3 max-w-3xl">Assemblée générale constitutive du 11 juillet 2026. Déclaration en préfecture transmise le 15 décembre 2026 ; récépissé, numéro RNA et publication au Journal officiel en attente. La composition du Bureau sera publiée après confirmation.</p></section>
      <section id="programmes" className={sec}><h2 className="text-2xl font-bold">Programmes</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{programs.map(([t, d]) => <div key={t} className="rounded-xl border border-slate-200 p-4 dark:border-slate-800"><h3 className="font-semibold">{t}</h3><p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{d}</p></div>)}</div></section>
      <section id="antennes" className={sec}><h2 className="text-2xl font-bold">Implantations</h2>
        <p className="mt-2 text-sm text-slate-500">Statut réel de chaque implantation. Aucune n'est présentée comme enregistrée localement sans justificatif officiel.</p>
        <ul className="mt-4 grid gap-2 sm:grid-cols-2">{branches.map(([n, s]) => <li key={n} className="rounded-lg border border-slate-200 p-3 dark:border-slate-800"><b>{n}</b><br /><span className="text-sm text-slate-600 dark:text-slate-400">{s}</span></li>)}</ul></section>
      <section className={sec}><h2 className="text-2xl font-bold">Notre impact</h2>
        {stats && (stats.projects_active || stats.beneficiaries || stats.distributions_done)
          ? <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
              <div><div className="text-3xl font-bold text-brand-700">{stats.projects_active}</div><div className="text-sm">projets actifs</div></div>
              <div><div className="text-3xl font-bold text-brand-700">{stats.beneficiaries ?? '< 5'}</div><div className="text-sm">bénéficiaires accompagnés</div></div>
              <div><div className="text-3xl font-bold text-brand-700">{stats.distributions_done}</div><div className="text-sm">distributions réalisées</div></div></div>
          : <p className="mt-3 text-slate-600 dark:text-slate-400">Les premiers résultats seront publiés ici dès qu'ils seront réels et vérifiés. Les chiffres sont agrégés et anonymes ; un effectif inférieur à 5 n'est jamais affiché.</p>}
      </section>
      <section id="actualites" className={sec}><h2 className="text-2xl font-bold">Actualités et campagnes</h2><p className="mt-3 text-slate-600 dark:text-slate-400">Aucune actualité publiée pour le moment.</p></section>
      <section id="partenaires" className={sec}><h2 className="text-2xl font-bold">Partenaires</h2><p className="mt-3 text-slate-600 dark:text-slate-400">Seuls les partenariats confirmés par une convention signée seront présentés ici.</p></section>
      <section id="dons" className={sec}><h2 className="text-2xl font-bold">Faire un don</h2>
        <p className="mt-3 max-w-3xl text-slate-600 dark:text-slate-400">Le don en ligne sera ouvert après réception du récépissé de déclaration, ouverture du compte bancaire de l'association et choix d'un prestataire de paiement. Aucun reçu fiscal n'est émis tant que l'éligibilité n'a pas été vérifiée.</p></section>
      <section id="rapports" className={sec}><h2 className="text-2xl font-bold">Rapports publics</h2><p className="mt-3 text-slate-600 dark:text-slate-400">Le premier rapport d'activité sera publié après le premier exercice.</p></section>
      <section id="engagement" className={sec}><h2 className="text-2xl font-bold">Bénévolat et recrutement</h2><p className="mt-3 text-slate-600 dark:text-slate-400">Pour proposer votre aide, écrivez-nous en précisant vos compétences et l'implantation souhaitée. Tout engagement implique l'adhésion au code de conduite et à la politique de protection de l'enfance.</p></section>
      <section id="contact" className={sec}><h2 className="text-2xl font-bold">Contact</h2>
        <p className="mt-3">ADESEP INTERNATIONAL — Rennes, France<br /><a className="text-brand-600 underline" href="mailto:adesepinternational.fr@gmail.com">adesepinternational.fr@gmail.com</a></p></section>
    </main>
    <footer className="mt-10 border-t border-slate-200 py-6 text-center text-xs text-slate-500 dark:border-slate-800">© ADESEP INTERNATIONAL — Données personnelles : contactez-nous pour exercer vos droits (RGPD). Ce site n'utilise pas de cookies de suivi.</footer>
  </div>
}
