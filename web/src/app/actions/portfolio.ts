"use server"

import { revalidatePath } from "next/cache"
import { createClient } from "@/lib/supabase/server"
import { findInstrument, getMarket } from "@/lib/market"
import { computePositions, validateOrder } from "@/lib/portfolio"
import type { AccountKind, Order, OrderSide, Portfolio } from "@/types"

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
 * Passe un ordre au cours figé. Action irréversible : l'interface ne l'appelle qu'après
 * confirmation explicite de l'utilisateur.
 */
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
        user_id: user.id,
        account_id: account.id,
        symbol: instrument.symbole,
        side: input.side,
        quantity: input.quantity,
        unit_price: instrument.cours,
        fees: 0,
        origin: "manuel",
    })
    if (insertError) return { ok: false, error: insertError.message }

    revalidatePath("/portefeuille")
    const verb = input.side === "achat" ? "Achat" : "Vente"
    return { ok: true, message: `${verb} de ${input.quantity} × ${instrument.nom} enregistré sur ${account.name}.` }
}
