"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { Bot, Wallet } from "lucide-react"
import { cn } from "@/lib/utils"

const navigation = [
    { name: "Assistant", href: "/worthy", icon: Bot, hint: "Niveaux 0 à 3, comparaison" },
    { name: "Portefeuille", href: "/portefeuille", icon: Wallet, hint: "Terrain de l'agent" },
]

export function Sidebar() {
    const pathname = usePathname()

    return (
        <div className="flex flex-col h-full bg-linear-to-b from-white/[0.04] to-transparent border-r border-white/[0.08] w-64 backdrop-blur-3xl">
            <div className="p-10">
                <span className="text-lg font-bold tracking-[0.2em] text-white uppercase">Worthy</span>
                <p className="mt-2 text-[10px] text-zinc-500 leading-relaxed">
                    Assistant pédagogique sur l&apos;épargne et les placements
                </p>
            </div>

            <nav className="flex-1 px-6 space-y-2">
                {navigation.map((item) => {
                    const isActive = pathname === item.href
                    return (
                        <Link
                            key={item.href}
                            href={item.href}
                            aria-label={item.name}
                            aria-current={isActive ? "page" : undefined}
                            className={cn(
                                "flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-300",
                                isActive
                                    ? "bg-white text-black shadow-[0_10px_30px_-5px_rgba(255,255,255,0.2)]"
                                    : "text-zinc-400 hover:text-white hover:bg-white/[0.05]"
                            )}
                        >
                            <item.icon className="w-4 h-4" />
                            <span>
                                <span className="block text-[10px] font-bold uppercase tracking-widest">{item.name}</span>
                                <span className="block text-[10px] text-zinc-600">{item.hint}</span>
                            </span>
                        </Link>
                    )
                })}
            </nav>

            <div className="p-6 text-[10px] text-zinc-600 leading-relaxed">
                Compte de démo, portefeuille fictif.
                <br />
                Pas un conseil en investissement.
            </div>
        </div>
    )
}
