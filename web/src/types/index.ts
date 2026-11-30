// Portefeuille fictif de démonstration (terrain de l'agent du niveau 2)

export type AccountKind = "pea" | "cto"
export type OrderSide = "achat" | "vente"
export type OrderOrigin = "demo" | "manuel" | "agent"

/** Instrument du marché figé (data/marche/cours.json). */
export interface Instrument {
    symbole: string
    nom: string
    type: "ETF" | "Action"
    eligible_pea: boolean
    cours: number
}

export interface Market {
    description: string
    date_cours: string
    devise: string
    instruments: Instrument[]
}

export interface Order {
    id: string
    account_id: string
    symbol: string
    side: OrderSide
    quantity: number
    unit_price: number
    fees: number
    origin: OrderOrigin
    executed_at: string
}

export interface Position {
    symbol: string
    name: string
    quantity: number
    averageCost: number // prix de revient moyen, frais d'achat inclus
    price: number // cours figé
    value: number
    invested: number
    pnl: number
    pnlPercent: number
}

export interface AccountView {
    id: string
    name: string
    kind: AccountKind
    positions: Position[]
    value: number
    invested: number
    pnl: number
}

export interface SavingsLine {
    id: string
    product: string
    label: string
    amount: number
}

export interface OrderView extends Order {
    account_name: string
    instrument_name: string
    amount: number
}

export interface Portfolio {
    accounts: AccountView[]
    savings: SavingsLine[]
    orders: OrderView[]
    totals: {
        securities: number
        savings: number
        total: number
        invested: number
        pnl: number
    }
    market: Market
}
