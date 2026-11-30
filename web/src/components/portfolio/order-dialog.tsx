"use client"

import { useMemo, useState, useTransition } from "react"
import { useRouter } from "next/navigation"
import { toast } from "sonner"
import { ShieldCheck, ArrowLeft } from "lucide-react"
import { placeOrder } from "@/app/actions/portfolio"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
    DialogTrigger,
} from "@/components/ui/dialog"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { formatEuro, formatNumber } from "@/lib/format"
import type { AccountView, Instrument, OrderSide } from "@/types"

interface OrderDialogProps {
    accounts: AccountView[]
    instruments: Instrument[]
    marketDate: string
}

/**
 * Ordre en 2 étapes : saisie, puis récapitulatif à confirmer.
 * Un ordre est une action irréversible : rien n'est enregistré avant le clic sur « Confirmer l'ordre ».
 */
export function OrderDialog({ accounts, instruments, marketDate }: OrderDialogProps) {
    const router = useRouter()
    const [open, setOpen] = useState(false)
    const [step, setStep] = useState<"saisie" | "confirmation">("saisie")
    const [accountId, setAccountId] = useState(accounts[0]?.id ?? "")
    const [side, setSide] = useState<OrderSide>("achat")
    const [symbol, setSymbol] = useState("")
    const [quantity, setQuantity] = useState("1")
    const [isPending, startTransition] = useTransition()

    const account = accounts.find(a => a.id === accountId)
    // Achat : instruments autorisés sur le compte ; vente : titres détenus sur le compte
    const choices = useMemo(() => {
        if (!account) return []
        if (side === "vente") {
            return account.positions.map(p => ({ symbole: p.symbol, nom: p.name, detail: `${formatNumber(p.quantity)} détenu(s)` }))
        }
        return instruments
            .filter(i => account.kind !== "pea" || i.eligible_pea)
            .map(i => ({ symbole: i.symbole, nom: i.nom, detail: formatEuro(i.cours) }))
    }, [account, side, instruments])

    const instrument = instruments.find(i => i.symbole === symbol)
    const qty = Number(quantity)
    const validQuantity = Number.isInteger(qty) && qty >= 1
    const amount = instrument && validQuantity ? qty * instrument.cours : 0
    const canReview = Boolean(account && instrument && validQuantity && choices.some(c => c.symbole === symbol))

    const reset = () => {
        setStep("saisie")
        setSymbol("")
        setQuantity("1")
    }

    const confirm = () => {
        if (!account || !instrument) return
        startTransition(async () => {
            const result = await placeOrder({ accountId: account.id, symbol: instrument.symbole, side, quantity: qty })
            if (result.ok) {
                toast.success(result.message)
                setOpen(false)
                reset()
                router.refresh()
            } else {
                toast.error(result.error)
                setStep("saisie")
            }
        })
    }

    return (
        <Dialog open={open} onOpenChange={(o) => { setOpen(o); if (!o) reset() }}>
            <DialogTrigger asChild>
                <Button className="h-11 rounded-xl bg-[#c5a059] text-black hover:bg-[#e2c695] text-xs font-bold uppercase tracking-widest">
                    Passer un ordre
                </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-[480px] glass-card border-white/10">
                {step === "saisie" ? (
                    <>
                        <DialogHeader>
                            <DialogTitle className="text-white">Passer un ordre</DialogTitle>
                            <DialogDescription>
                                Au cours figé du {marketDate}. Rien n&apos;est enregistré avant votre confirmation.
                            </DialogDescription>
                        </DialogHeader>

                        <div className="space-y-4">
                            <div className="grid grid-cols-2 gap-3">
                                <div className="space-y-2">
                                    <Label htmlFor="order-account">Compte</Label>
                                    <Select value={accountId} onValueChange={(v) => { setAccountId(v); setSymbol("") }}>
                                        <SelectTrigger id="order-account" className="w-full"><SelectValue /></SelectTrigger>
                                        <SelectContent>
                                            {accounts.map(a => <SelectItem key={a.id} value={a.id}>{a.name}</SelectItem>)}
                                        </SelectContent>
                                    </Select>
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="order-side">Sens</Label>
                                    <Select value={side} onValueChange={(v) => { setSide(v as OrderSide); setSymbol("") }}>
                                        <SelectTrigger id="order-side" className="w-full"><SelectValue /></SelectTrigger>
                                        <SelectContent>
                                            <SelectItem value="achat">Achat</SelectItem>
                                            <SelectItem value="vente">Vente</SelectItem>
                                        </SelectContent>
                                    </Select>
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="order-instrument">Instrument</Label>
                                <Select value={symbol} onValueChange={setSymbol}>
                                    <SelectTrigger id="order-instrument" className="w-full">
                                        <SelectValue placeholder={choices.length ? "Choisir un instrument" : "Aucun titre à vendre sur ce compte"} />
                                    </SelectTrigger>
                                    <SelectContent>
                                        {choices.map(c => (
                                            <SelectItem key={c.symbole} value={c.symbole}>
                                                {c.nom} <span className="text-zinc-500">· {c.detail}</span>
                                            </SelectItem>
                                        ))}
                                    </SelectContent>
                                </Select>
                                {side === "achat" && account?.kind === "pea" && (
                                    <p className="text-[11px] text-zinc-500">Seuls les instruments éligibles au PEA sont proposés.</p>
                                )}
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="quantity">Quantité</Label>
                                <Input
                                    id="quantity"
                                    type="number"
                                    min={1}
                                    step={1}
                                    value={quantity}
                                    onChange={(e) => setQuantity(e.target.value)}
                                />
                            </div>

                            {instrument && validQuantity && (
                                <p className="text-sm text-zinc-300">
                                    Montant estimé : <strong className="text-white">{formatEuro(amount)}</strong>
                                </p>
                            )}
                        </div>

                        <DialogFooter>
                            <Button disabled={!canReview} onClick={() => setStep("confirmation")}>
                                Vérifier l&apos;ordre
                            </Button>
                        </DialogFooter>
                    </>
                ) : (
                    <>
                        <DialogHeader>
                            <DialogTitle className="text-white flex items-center gap-2">
                                <ShieldCheck className="w-5 h-5 text-[#c5a059]" /> Confirmer l&apos;ordre
                            </DialogTitle>
                            <DialogDescription>Cette action est irréversible.</DialogDescription>
                        </DialogHeader>
                        <dl className="grid grid-cols-2 gap-y-2 text-sm rounded-xl border border-white/10 bg-white/[0.03] p-4">
                            <dt className="text-zinc-500">Compte</dt><dd className="text-white text-right">{account?.name}</dd>
                            <dt className="text-zinc-500">Sens</dt><dd className="text-white text-right">{side === "achat" ? "Achat" : "Vente"}</dd>
                            <dt className="text-zinc-500">Instrument</dt><dd className="text-white text-right">{instrument?.nom}</dd>
                            <dt className="text-zinc-500">Quantité</dt><dd className="text-white text-right">{qty}</dd>
                            <dt className="text-zinc-500">Cours</dt><dd className="text-white text-right">{instrument && formatEuro(instrument.cours)}</dd>
                            <dt className="text-zinc-500 font-bold">Montant</dt><dd className="text-white text-right font-bold">{formatEuro(amount)}</dd>
                        </dl>
                        <DialogFooter className="gap-2">
                            <Button variant="ghost" onClick={() => setStep("saisie")} disabled={isPending}>
                                <ArrowLeft className="w-4 h-4 mr-1" /> Modifier
                            </Button>
                            <Button onClick={confirm} disabled={isPending} className="bg-[#c5a059] text-black hover:bg-[#e2c695]">
                                {isPending ? "Enregistrement…" : "Confirmer l'ordre"}
                            </Button>
                        </DialogFooter>
                    </>
                )}
            </DialogContent>
        </Dialog>
    )
}
