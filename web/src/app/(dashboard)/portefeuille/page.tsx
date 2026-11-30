import { getPortfolio } from "@/app/actions/portfolio"
import { PortfolioView } from "@/components/portfolio/portfolio-view"
import { isSupabaseConfigured } from "@/lib/supabase/config"

export const dynamic = "force-dynamic"

export default async function PortefeuillePage() {
    if (!isSupabaseConfigured()) {
        return (
            <div className="max-w-xl space-y-3">
                <h1 className="text-3xl font-bold text-white">Portefeuille</h1>
                <p className="text-zinc-400">
                    Le portefeuille de démo est stocké dans la base Supabase locale, qui n&apos;est pas configurée.
                </p>
                <pre className="text-sm text-zinc-300 bg-black/40 rounded-xl p-4">cd web{"\n"}npm run db:start{"\n"}npm run db:env</pre>
            </div>
        )
    }
    const portfolio = await getPortfolio()
    return <PortfolioView portfolio={portfolio} />
}
