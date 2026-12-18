import { NextRequest, NextResponse } from "next/server"
import { getAgentPortfolio } from "@/app/actions/portfolio"
import { isSupabaseConfigured } from "@/lib/supabase/config"

/**
 * Relais vers l'API Python de l'assistant (python -m assistant serve).
 * Le navigateur n'appelle que ce site : pas de CORS, et l'URL du service reste côté serveur.
 */
const ASSISTANT_API_URL = process.env.ASSISTANT_API_URL ?? "http://127.0.0.1:8765"

export async function POST(request: NextRequest) {
    let body = await request.text()

    // Niveau 2 : l'agent consulte le portefeuille de démo (base Supabase), en lecture seule.
    // Un ordre qu'il prépare n'est enregistré que par le bouton « Confirmer l'ordre » (confirmAgentOrder).
    try {
        const payload = JSON.parse(body)
        if (payload?.level === 2 && isSupabaseConfigured()) {
            payload.portfolio = await getAgentPortfolio()
            body = JSON.stringify(payload)
        }
    } catch {
        // corps illisible ou base arrêtée : l'API Python répondra avec son propre portefeuille fictif
    }

    try {
        const res = await fetch(`${ASSISTANT_API_URL}/ask`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body,
            cache: "no-store",
        })
        const data = await res.json().catch(() => ({ error: "Réponse illisible de l'assistant" }))
        return NextResponse.json(data, { status: res.status })
    } catch {
        return NextResponse.json(
            {
                error:
                    "L'assistant Python ne répond pas. Lance-le avec : assistant/.venv/bin/python -m assistant serve",
            },
            { status: 503 }
        )
    }
}

export async function GET() {
    try {
        const res = await fetch(`${ASSISTANT_API_URL}/health`, { cache: "no-store" })
        return NextResponse.json(await res.json(), { status: res.status })
    } catch {
        return NextResponse.json({ status: "down" }, { status: 503 })
    }
}
