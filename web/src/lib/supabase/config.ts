/**
 * Supabase est optionnel pour la démo de l'assistant : sans ces variables,
 * le site démarre quand même (la page Assistant n'en a pas besoin),
 * mais les pages de portefeuille, budget et compte restent inaccessibles.
 */
export function isSupabaseConfigured(): boolean {
    return Boolean(
        process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY
    )
}
