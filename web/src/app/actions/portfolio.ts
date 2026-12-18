"use server"

import { revalidatePath } from "next/cache"
import { createClient } from "@/lib/supabase/server"
import { findInstrument, getMarket } from "@/lib/market"
import { computePositions, validateOrder } from "@/lib/portfolio"
import type { AccountKind, Order, OrderOrigin, OrderSide, Portfolio } from "@/types"

async function currentUser() {
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()
    if (!user) throw new Error("Session de démo absente : la base Supabase locale est-elle démarrée ?")
    return { supabase, user }
}

export async function getPortfolio(): Promise<Portfolio> {
    const { supabase, user } = await currentUser()
    const market = getMarket()

    const [accountsRes, ordersRes, savingsRes] = await Promise.all([
        supabase.from("accounts").select("id, name, kind").eq("user_id", user.id).order("created_at"),
        supabase.from("orders").select("*").eq("user_id", user.id).order("executed_at", { ascending: false }),
        supabase.from("savings").select("id, product, label, amount").eq("user_id", user.id).order("created_at"),
    ])
    for (const res of [accountsRes, ordersRes, savingsRes]) {
        if (res.error) throw res.error
    }
    const orders = (ordersRes.data ?? []) as Order[]

    const accounts = (accountsRes.data ?? []).map(account => {
        const positions = computePositions(orders.filter(o => o.account_id === account.id), market.instruments)
        const value = positions.reduce((sum, p) => sum + p.value, 0)
        const invested = positions.reduce((sum, p) => sum + p.invested, 0)
        return { ...account, kind: account.kind as AccountKind, positions, value, invested, pnl: value - invested }
    })
    const savings = (savingsRes.data ?? []).map(s => ({ ...s, amount: Number(s.amount) }))
    const accountNames = new Map(accounts.map(a => [a.id, a.name]))

    const securities = accounts.reduce((sum, a) => sum + a.value, 0)
    const invested = accounts.reduce((sum, a) => sum + a.invested, 0)
    const savingsTotal = savings.reduce((sum, s) => sum + s.amount, 0)

    return {
        accounts,
        savings,
        orders: orders.map(o => ({
            ...o,
            quantity: Number(o.quantity),
            unit_price: Number(o.unit_price),
            fees: Number(o.fees),
            account_name: accountNames.get(o.account_id) ?? "?",
            instrument_name: findInstrument(o.symbol)?.nom ?? o.symbol,
            amount: Number(o.quantity) * Number(o.unit_price),
        })),
        totals: {
            securities,
            savings: savingsTotal,
            total: securities + savingsTotal,
            invested,
            pnl: securities - invested,
        },
        market,
    }
}

export type PlaceOrderResult = { ok: true; message: string } | { ok: false; error: string }

/**
 * Enregistre un ordre au cours figé, après validation côté serveur. Action irréversible :
 * appelée uniquement après confirmation explicite de l'utilisateur dans l'interface.
 */
async function insertOrder(
    supabase: Awaited<ReturnType<typeof createClient>>,
    userId: string,
    account: { id: string; name: string; kind: string },
    input: { symbol: string; side: OrderSide; quantity: number },
    origin: OrderOrigin,
): Promise<PlaceOrderResult> {
    if (input.side !== "achat" && input.side !== "vente") return { ok: false, error: "Sens d'ordre invalide." }

    const { data: previous } = await supabase
        .from("orders")
        .select("*")
        .eq("account_id", account.id)
        .eq("symbol", input.symbol)
    const instrument = findInstrument(input.symbol)
    const held = computePositions((previous ?? []) as Order[], getMarket().instruments)
        .find(p => p.symbol === input.symbol)?.quantity ?? 0

    const error = validateOrder({
        kind: account.kind as AccountKind,
        side: input.side,
        quantity: input.quantity,
        instrument,
        heldQuantity: held,
    })
    if (error || !instrument) return { ok: false, error: error ?? "Instrument inconnu." }

    const { error: insertError } = await supabase.from("orders").insert({
        user_id: userId,
        account_id: account.id,
        symbol: instrument.symbole,
        side: input.side,
        quantity: input.quantity,
        unit_price: instrument.cours,
        fees: 0,
        origin,
    })
    if (insertError) return { ok: false, error: insertError.message }

    revalidatePath("/portefeuille")
    const verb = input.side === "achat" ? "Achat" : "Vente"
    return { ok: true, message: `${verb} de ${input.quantity} × ${instrument.nom} enregistré sur ${account.name}.` }
}

/** Ordre passé à la main depuis la page Portefeuille (après la fenêtre de confirmation). */
export async function placeOrder(input: {
    accountId: string
    symbol: string
    side: OrderSide
    quantity: number
}): Promise<PlaceOrderResult> {
    const { supabase, user } = await currentUser()
    const { data: account } = await supabase
        .from("accounts")
        .select("id, name, kind")
        .eq("id", input.accountId)
        .eq("user_id", user.id)
        .maybeSingle()
    if (!account) return { ok: false, error: "Compte introuvable." }
    return insertOrder(supabase, user.id, account, input, "manuel")
}

/**
 * Ordre préparé par l'agent du niveau 2, exécuté quand l'utilisateur clique sur « Confirmer l'ordre ».
 * L'enveloppe (PEA ou CTO) désigne le compte de démo correspondant.
 */
export async function confirmAgentOrder(input: {
    envelope: "PEA" | "CTO"
    symbol: string
    side: OrderSide
    quantity: number
}): Promise<PlaceOrderResult> {
    const kind = input.envelope === "PEA" ? "pea" : input.envelope === "CTO" ? "cto" : null
    if (!kind) return { ok: false, error: "Enveloppe invalide." }
    const { supabase, user } = await currentUser()
    const { data: account } = await supabase
        .from("accounts")
        .select("id, name, kind")
        .eq("user_id", user.id)
        .eq("kind", kind)
        .order("created_at")
        .limit(1)
        .maybeSingle()
    if (!account) return { ok: false, error: `Aucun compte ${input.envelope} dans le portefeuille de démo.` }
    return insertOrder(supabase, user.id, account, input, "agent")
}

/** Portefeuille au format des outils de l'agent (assistant/src/assistant/api.py, champ `portfolio`). */
export async function getAgentPortfolio() {
    const portfolio = await getPortfolio()
    return {
        liquidites_eur: null, // le portefeuille de démo ne suit pas de liquidités
        positions: portfolio.accounts.flatMap(account =>
            account.positions.map(p => ({
                symbole: p.symbol,
                enveloppe: account.kind === "pea" ? "PEA" : "CTO",
                quantite: p.quantity,
                pru_eur: Math.round(p.averageCost * 100) / 100,
            }))
        ),
        ordres: portfolio.orders.slice(0, 5).map(o => ({
            symbole: o.symbol,
            sens: o.side,
            quantite: o.quantity,
            compte: o.account_name,
            cours_eur: o.unit_price,
            origine: o.origin,
            date: o.executed_at.slice(0, 10),
        })),
    }
}
