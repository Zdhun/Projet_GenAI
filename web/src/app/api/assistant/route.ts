import { NextRequest, NextResponse } from "next/server"

/**
 * Relais vers l'API Python de l'assistant (python -m assistant serve).
 * Le navigateur n'appelle que ce site : pas de CORS, et l'URL du service reste côté serveur.
 */
const ASSISTANT_API_URL = process.env.ASSISTANT_API_URL ?? "http://127.0.0.1:8765"

export async function POST(request: NextRequest) {
    const body = await request.text()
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
