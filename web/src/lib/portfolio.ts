import type { AccountKind, Instrument, Order, Position } from "@/types"

/**
 * Positions d'un compte à partir de ses ordres, par la méthode du prix de revient moyen pondéré :
 * un achat ajoute (quantité × prix + frais) au coût ; une vente retire la part du coût correspondant
 * aux titres vendus, sans changer le prix de revient moyen.
 */
export function computePositions(orders: Order[], instruments: Instrument[]): Position[] {
    const bySymbol = new Map<string, { quantity: number; cost: number }>()
    const sorted = [...orders].sort((a, b) => a.executed_at.localeCompare(b.executed_at))

    for (const order of sorted) {
        const line = bySymbol.get(order.symbol) ?? { quantity: 0, cost: 0 }
        const quantity = Number(order.quantity)
        if (order.side === "achat") {
            line.cost += quantity * Number(order.unit_price) + Number(order.fees)
            line.quantity += quantity
        } else if (line.quantity > 0) {
            const average = line.cost / line.quantity
            line.cost -= average * quantity
            line.quantity -= quantity
        }
        bySymbol.set(order.symbol, line)
    }

    const positions: Position[] = []
    for (const [symbol, { quantity, cost }] of bySymbol) {
        if (quantity <= 1e-9) continue
        const instrument = instruments.find(i => i.symbole === symbol)
        const price = instrument?.cours ?? 0
        const value = quantity * price
        positions.push({
            symbol,
            name: instrument?.nom ?? symbol,
            quantity,
            averageCost: cost / quantity,
            price,
            value,
            invested: cost,
            pnl: value - cost,
            pnlPercent: cost > 0 ? ((value - cost) / cost) * 100 : 0,
        })
    }
    return positions.sort((a, b) => b.value - a.value)
}

export interface OrderRequest {
    kind: AccountKind
    side: "achat" | "vente"
    quantity: number
    instrument: Instrument | undefined
    heldQuantity: number
}

/** Règles d'un ordre ; renvoie un message d'erreur en français, ou null si l'ordre est valable. */
export function validateOrder({ kind, side, quantity, instrument, heldQuantity }: OrderRequest): string | null {
    if (!instrument) return "Instrument inconnu du marché pédagogique."
    if (!Number.isInteger(quantity) || quantity < 1) return "La quantité doit être un nombre entier d'au moins 1 titre."
    if (quantity > 100_000) return "Quantité trop élevée."
    if (side === "achat" && kind === "pea" && !instrument.eligible_pea) {
        return `${instrument.nom} n'est pas éligible au PEA : passez l'ordre sur un compte-titres.`
    }
    if (side === "vente" && quantity > heldQuantity) {
        return `Vous ne détenez que ${heldQuantity} titre(s) ${instrument.nom} sur ce compte.`
    }
    return null
}
