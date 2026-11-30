import { readFileSync } from "node:fs"
import path from "node:path"
import type { Instrument, Market } from "@/types"

/**
 * Marché pédagogique figé, partagé avec l'agent Python : data/marche/cours.json à la racine du dépôt.
 * Des cours figés rendent la démo et l'évaluation reproductibles (même ordre, même prix, à chaque essai).
 */
const MARKET_FILE = path.resolve(process.cwd(), "..", "data", "marche", "cours.json")

let cache: Market | null = null

export function getMarket(): Market {
    if (!cache) {
        cache = JSON.parse(readFileSync(MARKET_FILE, "utf8")) as Market
    }
    return cache
}

export function findInstrument(symbol: string): Instrument | undefined {
    return getMarket().instruments.find(i => i.symbole === symbol)
}
