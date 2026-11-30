import { Bot, Hand, Sparkles } from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { formatDate, formatEuro, formatNumber, formatPercent } from "@/lib/format"
import { cn } from "@/lib/utils"
import type { OrderOrigin, Portfolio } from "@/types"
import { OrderDialog } from "./order-dialog"

const ORIGIN: Record<OrderOrigin, { label: string; icon: typeof Bot; className: string }> = {
    agent: { label: "Agent", icon: Bot, className: "bg-purple-500/15 border-purple-500/40 text-purple-200" },
    manuel: { label: "Manuel", icon: Hand, className: "bg-white/5 border-white/15 text-zinc-300" },
    demo: { label: "Démo", icon: Sparkles, className: "bg-white/[0.02] border-white/10 text-zinc-500" },
}

function Pnl({ value, percent }: { value: number; percent?: number }) {
    return (
        <span className={cn("font-medium", value >= 0 ? "text-emerald-400" : "text-rose-400")}>
            {value >= 0 ? "+" : ""}{formatEuro(value)}
            {percent !== undefined && <span className="ml-1 text-xs opacity-80">({formatPercent(percent)})</span>}
        </span>
    )
}

function Stat({ label, children }: { label: string; children: React.ReactNode }) {
    return (
        <div className="rounded-2xl glass-card p-5">
            <p className="text-[10px] font-bold uppercase tracking-widest text-zinc-500 mb-2">{label}</p>
            <div className="text-2xl font-bold text-white">{children}</div>
        </div>
    )
}

export function PortfolioView({ portfolio }: { portfolio: Portfolio }) {
    const { accounts, savings, orders, totals, market } = portfolio
    const marketDate = formatDate(market.date_cours)

    return (
        <div className="space-y-10">
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight text-white mb-2">Portefeuille</h1>
                    <p className="text-sm text-zinc-500 max-w-2xl">
                        Portefeuille fictif du compte de démo : c&apos;est ce que l&apos;agent lit et modifie.
                        Valorisé aux cours figés du {marketDate}.
                    </p>
                </div>
                <OrderDialog accounts={accounts} instruments={market.instruments} marketDate={marketDate} />
            </div>

            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
                <Stat label="Total">{formatEuro(totals.total)}</Stat>
                <Stat label="Titres (PEA, compte-titres)">{formatEuro(totals.securities)}</Stat>
                <Stat label="Épargne (livrets, fonds euros)">{formatEuro(totals.savings)}</Stat>
                <Stat label="Plus ou moins-value latente"><Pnl value={totals.pnl} /></Stat>
            </div>

            {accounts.map(account => (
                <section key={account.id} className="rounded-2xl glass-card p-6 space-y-4">
                    <div className="flex flex-wrap items-baseline justify-between gap-3">
                        <h2 className="text-lg font-bold text-white flex items-center gap-2">
                            {account.name}
                            <Badge variant="outline" className="uppercase text-[10px]">{account.kind === "pea" ? "PEA" : "CTO"}</Badge>
                        </h2>
                        <p className="text-sm text-zinc-400">
                            {formatEuro(account.value)} · <Pnl value={account.pnl} />
                        </p>
                    </div>
                    {account.positions.length === 0 ? (
                        <p className="text-sm text-zinc-500">Aucune position.</p>
                    ) : (
                        <Table>
                            <TableHeader>
                                <TableRow>
                                    <TableHead>Instrument</TableHead>
                                    <TableHead className="text-right">Quantité</TableHead>
                                    <TableHead className="text-right">Prix de revient</TableHead>
                                    <TableHead className="text-right">Cours</TableHead>
                                    <TableHead className="text-right">Valeur</TableHead>
                                    <TableHead className="text-right">+/- value</TableHead>
                                </TableRow>
                            </TableHeader>
                            <TableBody>
                                {account.positions.map(p => (
                                    <TableRow key={p.symbol}>
                                        <TableCell>
                                            <span className="text-white">{p.name}</span>
                                            <span className="ml-2 text-xs text-zinc-500">{p.symbol}</span>
                                        </TableCell>
                                        <TableCell className="text-right">{formatNumber(p.quantity)}</TableCell>
                                        <TableCell className="text-right">{formatEuro(p.averageCost)}</TableCell>
                                        <TableCell className="text-right">{formatEuro(p.price)}</TableCell>
                                        <TableCell className="text-right text-white">{formatEuro(p.value)}</TableCell>
                                        <TableCell className="text-right"><Pnl value={p.pnl} percent={p.pnlPercent} /></TableCell>
                                    </TableRow>
                                ))}
                            </TableBody>
                        </Table>
                    )}
                </section>
            ))}

            <section className="rounded-2xl glass-card p-6 space-y-4">
                <h2 className="text-lg font-bold text-white">Épargne</h2>
                <div className="grid sm:grid-cols-3 gap-3">
                    {savings.map(s => (
                        <div key={s.id} className="rounded-xl border border-white/10 bg-white/[0.02] p-4">
                            <p className="text-xs text-zinc-500">{s.label}</p>
                            <p className="text-lg font-bold text-white">{formatEuro(s.amount)}</p>
                        </div>
                    ))}
                </div>
            </section>

            <section className="rounded-2xl glass-card p-6 space-y-4">
                <h2 className="text-lg font-bold text-white">Historique des ordres</h2>
                <Table>
                    <TableHeader>
                        <TableRow>
                            <TableHead>Date</TableHead>
                            <TableHead>Origine</TableHead>
                            <TableHead>Compte</TableHead>
                            <TableHead>Sens</TableHead>
                            <TableHead>Instrument</TableHead>
                            <TableHead className="text-right">Quantité</TableHead>
                            <TableHead className="text-right">Cours</TableHead>
                            <TableHead className="text-right">Montant</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        {orders.map(o => {
                            const origin = ORIGIN[o.origin]
                            const Icon = origin.icon
                            return (
                                <TableRow key={o.id}>
                                    <TableCell>{formatDate(o.executed_at)}</TableCell>
                                    <TableCell>
                                        <span className={cn("inline-flex items-center gap-1 px-2 py-0.5 rounded-md border text-[10px] font-bold uppercase", origin.className)}>
                                            <Icon className="w-3 h-3" /> {origin.label}
                                        </span>
                                    </TableCell>
                                    <TableCell>{o.account_name}</TableCell>
                                    <TableCell className={o.side === "achat" ? "text-emerald-400" : "text-rose-400"}>
                                        {o.side === "achat" ? "Achat" : "Vente"}
                                    </TableCell>
                                    <TableCell>{o.instrument_name}</TableCell>
                                    <TableCell className="text-right">{formatNumber(o.quantity)}</TableCell>
                                    <TableCell className="text-right">{formatEuro(o.unit_price)}</TableCell>
                                    <TableCell className="text-right text-white">{formatEuro(o.amount)}</TableCell>
                                </TableRow>
                            )
                        })}
                    </TableBody>
                </Table>
            </section>
        </div>
    )
}
