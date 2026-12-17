import { createClient } from '@supabase/supabase-js'

const url = import.meta.env.VITE_SUPABASE_URL as string
const key = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY as string

if (!url || !key) {
  // eslint-disable-next-line no-console
  console.error('Configuration Supabase manquante (VITE_SUPABASE_URL / VITE_SUPABASE_PUBLISHABLE_KEY).')
}

// Clé publique uniquement : toutes les autorisations sont contrôlées par les politiques RLS de la base.
export const supabase = createClient(url, key, {
  auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true }
})

/** Traduit les erreurs techniques en messages compréhensibles. */
export function humanError(e: any): string {
  const m: string = e?.message || String(e)
  if (/row-level security|violates row-level/i.test(m)) return 'Accès refusé : votre rôle ne permet pas cette action sur cette antenne.'
  if (/Invalid login credentials/i.test(m)) return 'Email ou mot de passe incorrect.'
  if (/Email not confirmed/i.test(m)) return 'Adresse email non confirmée. Ouvrez le lien reçu par email ou contactez l\'administrateur.'
  if (/duplicate key/i.test(m)) return 'Cet enregistrement existe déjà.'
  if (/violates foreign key/i.test(m)) return 'Une référence liée est introuvable ou inaccessible.'
  if (/violates check constraint/i.test(m)) return 'Valeur non autorisée : ' + m
  if (/Failed to fetch|NetworkError/i.test(m)) return 'Connexion impossible : vérifiez votre réseau.'
  return m
}
