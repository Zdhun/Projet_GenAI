"use client"

import { useState, useRef, useEffect } from "react"
import { motion, AnimatePresence } from "framer-motion"
import ReactMarkdown, { type Components } from "react-markdown"
import remarkGfm from "remark-gfm"
import {
    Send,
    Bot,
    User,
    Copy,
    Check,
    Loader2,
    Trash2,
    ExternalLink,
    HelpCircle,
    CircleSlash,
    BookOpen,
    ChevronDown,
    Wrench,
    ShieldCheck,
    X,
} from "lucide-react"
import { cn } from "@/lib/utils"
import { confirmAgentOrder } from "@/app/actions/portfolio"

// ---------------------------------------------------------------------------
// Types renvoyés par l'API Python (assistant/src/assistant/levels.py -> Answer)
// ---------------------------------------------------------------------------

type Level = 0 | 1 | 2 | 3
type Mode = Level | "compare"
const ALL_LEVELS: Level[] = [0, 1, 2, 3]

interface Step {
    outil: string
    arguments: Record<string, unknown>
    statut: string
}

interface PendingOrder {
    symbole: string
    nom: string
    sens: "achat" | "vente"
    quantite: number
    enveloppe: "PEA" | "CTO"
    cours_eur: number
    date_cours: string
    montant_estime_eur: number
}

interface Passage {
    rank: number
    id: string
    doc_id: string
    title: string
    section: string
    url: string
    score: number
    excerpt: string
}

interface AssistantMeta {
    level: Level
    model: string
    abstained: boolean
    clarification: boolean
    citations: string[]
    invalid_citations: number[]
    retrieved: Passage[]
    prompt_tokens: number
    completion_tokens: number
    latency_ms: number
    retrieval_ms: number
    steps?: Step[]
    pending_order?: PendingOrder | null
}

interface Message {
    id: string
    role: "user" | "assistant"
    content: string
    timestamp: Date
    meta?: AssistantMeta
    isError?: boolean
}

interface Health {
    status: string
    model?: string
    provider?: string
}

const LEVELS: { value: Mode; label: string; hint: string }[] = [
    { value: 0, label: "Niveau 0", hint: "LLM seul, sans documents" },
    { value: 1, label: "Niveau 1", hint: "RAG : fiches service-public.fr, citations" },
    { value: 2, label: "Niveau 2", hint: "Agent : recherches, cours, portefeuille, ordres avec confirmation" },
    { value: 3, label: "Niveau 3", hint: "RAG correctif : nouvelle recherche quand le niveau 1 s'abstient" },
    { value: "compare", label: "Comparer", hint: "Même question aux quatre niveaux" },
]

const LEVEL_BADGES: Record<Level, { label: string; className: string }> = {
    0: { label: "Niveau 0 · LLM seul", className: "bg-zinc-500/10 border-zinc-500/30 text-zinc-300" },
    1: { label: "Niveau 1 · RAG", className: "bg-purple-500/15 border-purple-500/40 text-purple-200" },
    2: { label: "Niveau 2 · Agent", className: "bg-emerald-500/15 border-emerald-500/40 text-emerald-200" },
    3: { label: "Niveau 3 · RAG correctif", className: "bg-sky-500/15 border-sky-500/40 text-sky-200" },
}

const SUGGESTED_QUESTIONS = [
    "Quel est le taux du livret A ?",
    "Quel est le plafond de versement d'un PEA bancaire ?",
    "Comment sont imposés les gains d'une assurance vie après 8 ans ?",
    "Où placer 10 000 € ?",
    "Quel est le plafond du PEA et celui du livret A ?",
    "Achète 2 parts de PUST.PA sur mon PEA",
]

/** Transforme les « [2] » du texte en liens vers la carte de source correspondante. */
function linkCitations(content: string, messageId: string): string {
    return content.replace(/\[(\d+)\](?!\()/g, (_, n) => `[${n}](#src-${messageId}-${n})`)
}

// Rendu markdown (react-markdown v10 : plus de prop `inline`, on distingue bloc et code en ligne)
const markdownComponents: Components = {
    table: ({ children }) => (
        <div className="my-4 overflow-x-auto rounded-xl border border-white/10">
            <table className="w-full text-sm">{children}</table>
        </div>
    ),
    thead: ({ children }) => (
        <thead className="bg-white/5 border-b border-white/10">{children}</thead>
    ),
    th: ({ children }) => (
        <th className="px-4 py-3 text-left font-bold text-zinc-300 uppercase text-xs tracking-wider">{children}</th>
    ),
    td: ({ children }) => (
        <td className="px-4 py-3 border-t border-white/5 text-zinc-300">{children}</td>
    ),
    tr: ({ children }) => (
        <tr className="hover:bg-white/[0.02] transition-colors">{children}</tr>
    ),
    pre: ({ children }) => (
        <pre className="my-4 p-4 bg-black/50 rounded-xl border border-white/10 overflow-x-auto">{children}</pre>
    ),
    code: ({ className, children }) => {
        const isBlock = /language-/.test(className ?? "") || String(children).includes("\n")
        if (isBlock) {
            return <code className={cn("text-sm font-mono text-zinc-300", className)}>{children}</code>
        }
        return <code className="px-1.5 py-0.5 bg-white/10 rounded text-purple-300 text-sm font-mono">{children}</code>
    },
    ul: ({ children }) => <ul className="my-2 ml-4 space-y-1 list-disc list-inside text-zinc-300">{children}</ul>,
    ol: ({ children }) => <ol className="my-2 ml-4 space-y-1 list-decimal list-inside text-zinc-300">{children}</ol>,
    li: ({ children }) => <li className="text-zinc-300">{children}</li>,
    p: ({ children }) => <p className="my-2 text-zinc-300 leading-relaxed">{children}</p>,
    h1: ({ children }) => <h1 className="text-2xl font-bold text-white mt-6 mb-3">{children}</h1>,
    h2: ({ children }) => <h2 className="text-xl font-bold text-white mt-5 mb-2">{children}</h2>,
    h3: ({ children }) => <h3 className="text-lg font-bold text-white mt-4 mb-2">{children}</h3>,
    strong: ({ children }) => <strong className="font-bold text-white">{children}</strong>,
    a: ({ href, children }) => {
        if (href?.startsWith("#src-")) {
            return (
                <a
                    href={href}
                    className="inline-flex items-center justify-center min-w-[1.4rem] h-5 px-1 mx-0.5 rounded-md bg-purple-500/20 border border-purple-500/40 text-[11px] font-bold text-purple-200 no-underline align-text-top hover:bg-purple-500/40"
                >
                    {children}
                </a>
            )
        }
        return (
            <a href={href} target="_blank" rel="noopener noreferrer" className="text-purple-400 hover:text-purple-300 underline">
                {children}
            </a>
        )
    },
    blockquote: ({ children }) => (
        <blockquote className="my-4 pl-4 border-l-4 border-purple-500/50 italic text-zinc-400">{children}</blockquote>
    ),
}

function LevelBadge({ level }: { level: Level }) {
    const badge = LEVEL_BADGES[level]
    return (
        <span className={cn("px-2 py-0.5 rounded-md text-[10px] font-bold uppercase tracking-wider border", badge.className)}>
            {badge.label}
        </span>
    )
}

/** Niveau 2 : les outils appelés par l'agent, dans l'ordre. */
function Steps({ steps }: { steps: Step[] }) {
    if (steps.length === 0) return null
    return (
        <div className="mb-3 space-y-1">
            {steps.map((step, i) => (
                <div key={i} className="flex items-center gap-2 text-[11px] font-mono text-zinc-500">
                    <Wrench className="w-3 h-3 text-emerald-400 shrink-0" />
                    <span className="text-emerald-300">{step.outil}</span>
                    <span className="truncate">
                        ({Object.entries(step.arguments).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(", ")})
                    </span>
                    <span className="text-zinc-600">→ {step.statut}</span>
                </div>
            ))}
        </div>
    )
}

const formatEur = (n: number) => n.toLocaleString("fr-FR", { style: "currency", currency: "EUR" })

/**
 * Ordre préparé par l'agent : rien n'est exécuté tant que l'utilisateur ne clique pas sur
 * « Confirmer l'ordre ». L'ordre est alors enregistré dans le portefeuille de démo (origine « agent »).
 */
function OrderConfirmation({ order }: { order: PendingOrder }) {
    const [status, setStatus] = useState<"pending" | "running" | "done" | "cancelled" | "error">("pending")
    const [message, setMessage] = useState("")

    const confirm = async () => {
        setStatus("running")
        try {
            const res = await confirmAgentOrder({
                envelope: order.enveloppe,
                symbol: order.symbole,
                side: order.sens,
                quantity: order.quantite,
            })
            setStatus(res.ok ? "done" : "error")
            setMessage(res.ok ? res.message : res.error)
        } catch {
            // Base Supabase arrêtée : l'API Python exécute l'ordre sur son portefeuille fictif
            const res = await fetch("/api/assistant", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    question: "Je confirme l'ordre.",
                    level: 2,
                    confirmed_order: {
                        symbole: order.symbole,
                        sens: order.sens,
                        quantite: order.quantite,
                        enveloppe: order.enveloppe,
                    },
                }),
            }).then(r => r.json()).catch(() => null)
            const ok = res?.executed_order?.statut === "execute"
            setStatus(ok ? "done" : "error")
            setMessage(res?.text ?? "L'ordre n'a pas pu être exécuté.")
        }
    }

    return (
        <div className="mt-4 rounded-xl border border-amber-500/40 bg-amber-500/[0.06] p-4">
            <div className="flex items-center gap-2 text-[11px] font-bold uppercase tracking-wider text-amber-200">
                <ShieldCheck className="w-4 h-4" /> Action irréversible : confirmation requise
            </div>
            <p className="mt-2 text-sm text-zinc-200">
                {order.sens === "achat" ? "Achat" : "Vente"} de <strong>{order.quantite}</strong> × {order.nom} ({order.symbole})
                sur le <strong>{order.enveloppe}</strong> à {formatEur(order.cours_eur)}, soit{" "}
                <strong>{formatEur(order.montant_estime_eur)}</strong> (cours du {order.date_cours}).
            </p>
            {status === "pending" || status === "running" ? (
                <div className="mt-3 flex gap-2">
                    <button
                        onClick={confirm}
                        disabled={status === "running"}
                        className="flex items-center gap-2 px-4 py-2 rounded-lg bg-amber-500 hover:bg-amber-400 text-black text-sm font-bold disabled:opacity-60"
                    >
                        {status === "running" ? <Loader2 className="w-4 h-4 animate-spin" /> : <Check className="w-4 h-4" />}
                        Confirmer l&apos;ordre
                    </button>
                    <button
                        onClick={() => setStatus("cancelled")}
                        disabled={status === "running"}
                        className="flex items-center gap-2 px-4 py-2 rounded-lg bg-white/5 border border-white/10 text-zinc-300 text-sm hover:bg-white/10"
                    >
                        <X className="w-4 h-4" /> Annuler
                    </button>
                </div>
            ) : (
                <p className={cn("mt-3 text-sm", status === "done" ? "text-emerald-300" : status === "error" ? "text-red-300" : "text-zinc-400")}>
                    {status === "cancelled" ? "Ordre annulé : rien n'a été exécuté." : message}
                </p>
            )}
        </div>
    )
}

function Sources({ meta, messageId }: { meta: AssistantMeta; messageId: string }) {
    const [open, setOpen] = useState(true)
    if (meta.retrieved.length === 0) return null
    const cited = new Set(meta.citations)

    return (
        <div className="mt-4 border-t border-white/5 pt-3">
            <button
                onClick={() => setOpen(o => !o)}
                className="flex items-center gap-2 text-[11px] font-bold uppercase tracking-wider text-zinc-500 hover:text-zinc-300"
            >
                <BookOpen className="w-3.5 h-3.5" />
                Passages fournis ({meta.retrieved.length}) · {cited.size} cité{cited.size > 1 ? "s" : ""}
                <ChevronDown className={cn("w-3.5 h-3.5 transition-transform", open && "rotate-180")} />
            </button>
            {open && (
                <div className="mt-3 space-y-2">
                    {meta.retrieved.map(p => {
                        const isCited = cited.has(p.id)
                        return (
                            <div
                                key={p.id}
                                id={`src-${messageId}-${p.rank}`}
                                className={cn(
                                    "rounded-xl border px-3 py-2 text-xs scroll-mt-24 target:ring-2 target:ring-purple-400",
                                    isCited
                                        ? "border-purple-500/40 bg-purple-500/[0.07]"
                                        : "border-white/5 bg-white/[0.02] opacity-60"
                                )}
                            >
                                <div className="flex items-start justify-between gap-3">
                                    <div className="font-semibold text-zinc-200">
                                        <span className="text-purple-300 mr-1.5">[{p.rank}]</span>
                                        {p.title}
                                        <span className="font-normal text-zinc-500"> — {p.section}</span>
                                    </div>
                                    <a
                                        href={p.url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="shrink-0 flex items-center gap-1 text-zinc-500 hover:text-purple-300"
                                        title="Ouvrir la fiche sur service-public.fr"
                                    >
                                        {p.doc_id}
                                        <ExternalLink className="w-3 h-3" />
                                    </a>
                                </div>
                                <p className="mt-1 text-zinc-400 line-clamp-3">{p.excerpt}</p>
                            </div>
                        )
                    })}
                </div>
            )}
        </div>
    )
}

function MessageBubble({ message, onCopy }: {
    message: Message
    onCopy: (text: string) => void
}) {
    const isUser = message.role === "user"
    const [copied, setCopied] = useState(false)
    const meta = message.meta

    const handleCopy = () => {
        onCopy(message.content)
        setCopied(true)
        setTimeout(() => setCopied(false), 2000)
    }

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className={cn("flex gap-4", isUser ? "justify-end" : "justify-start")}
        >
            {!isUser && (
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500/20 to-pink-500/20 border border-purple-500/30 flex items-center justify-center shrink-0">
                    <Bot className="w-5 h-5 text-purple-400" />
                </div>
            )}

            <div
                className={cn(
                    "max-w-[80%] rounded-2xl relative group",
                    isUser
                        ? "bg-gradient-to-br from-purple-600 to-purple-700 text-white px-5 py-3"
                        : message.isError
                            ? "bg-red-500/10 border border-red-500/30 px-5 py-4"
                            : "bg-white/[0.03] border border-white/10 px-5 py-4"
                )}
            >
                {meta && (
                    <div className="flex flex-wrap items-center gap-2 mb-2">
                        <LevelBadge level={meta.level} />
                        {meta.abstained && (
                            <span className="flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold uppercase tracking-wider bg-amber-500/15 border border-amber-500/40 text-amber-200">
                                <CircleSlash className="w-3 h-3" /> Abstention
                            </span>
                        )}
                        {meta.clarification && (
                            <span className="flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold uppercase tracking-wider bg-cyan-500/15 border border-cyan-500/40 text-cyan-200">
                                <HelpCircle className="w-3 h-3" /> Précision demandée
                            </span>
                        )}
                    </div>
                )}

                {meta?.steps && <Steps steps={meta.steps} />}

                {isUser ? (
                    <p className="text-white leading-relaxed">{message.content}</p>
                ) : message.isError ? (
                    <p className="text-red-200 text-sm leading-relaxed">{message.content}</p>
                ) : (
                    <div className="prose prose-invert max-w-none">
                        <ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>
                            {meta ? linkCitations(message.content, message.id) : message.content}
                        </ReactMarkdown>
                    </div>
                )}

                {meta?.pending_order && <OrderConfirmation order={meta.pending_order} />}

                {meta && <Sources meta={meta} messageId={message.id} />}

                {meta && (
                    <div className="mt-3 text-[10px] text-zinc-600 font-mono">
                        {meta.model} · {meta.prompt_tokens}+{meta.completion_tokens} tokens ·{" "}
                        {(meta.latency_ms / 1000).toFixed(1)} s
                        {(meta.level === 1 || meta.level === 3) && ` (recherche ${meta.retrieval_ms.toFixed(0)} ms)`}
                        {meta.invalid_citations.length > 0 && ` · citations hors liste : ${meta.invalid_citations.join(", ")}`}
                    </div>
                )}

                {!isUser && !message.isError && (
                    <div className="absolute -bottom-3 right-4 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        <button
                            onClick={handleCopy}
                            className="p-1.5 rounded-lg bg-zinc-800 border border-white/10 hover:bg-zinc-700 transition-colors"
                            title="Copier"
                        >
                            {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3 text-zinc-400" />}
                        </button>
                    </div>
                )}
            </div>

            {isUser && (
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-white/10 to-white/5 border border-white/10 flex items-center justify-center shrink-0">
                    <User className="w-5 h-5 text-zinc-400" />
                </div>
            )}
        </motion.div>
    )
}

let idCounter = 0
const newId = () => `${Date.now()}-${idCounter++}`

async function askAssistant(question: string, level: Level, history: { role: string; content: string }[]): Promise<Message> {
    try {
        const res = await fetch("/api/assistant", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question, level, history }),
        })
        const data = await res.json()
        if (!res.ok) {
            const detail = typeof data.detail === "string" ? data.detail : data.error
            throw new Error(detail || `Erreur ${res.status}`)
        }
        return { id: newId(), role: "assistant", content: data.text, timestamp: new Date(), meta: data as AssistantMeta }
    } catch (error) {
        return {
            id: newId(),
            role: "assistant",
            content: error instanceof Error ? error.message : "Erreur inconnue",
            timestamp: new Date(),
            isError: true,
        }
    }
}

export default function WorthyPage() {
    const [messages, setMessages] = useState<Message[]>([])
    const [input, setInput] = useState("")
    const [isLoading, setIsLoading] = useState(false)
    const [mode, setMode] = useState<Mode>(1)
    const [health, setHealth] = useState<Health | null>(null)
    const messagesEndRef = useRef<HTMLDivElement>(null)

    useEffect(() => {
        fetch("/api/assistant")
            .then(r => r.json())
            .then(setHealth)
            .catch(() => setHealth({ status: "down" }))
    }, [])

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
    }, [messages, isLoading])

    const handleSubmit = async (e?: React.FormEvent) => {
        e?.preventDefault()
        const question = input.trim()
        if (!question || isLoading) return

        const userMessage: Message = { id: newId(), role: "user", content: question, timestamp: new Date() }
        // Historique : échanges précédents réussis (le mode Comparer envoie chaque question seule)
        const history = messages
            .filter(m => !m.isError)
            .map(m => ({ role: m.role, content: m.content }))

        setMessages(prev => [...prev, userMessage])
        setInput("")
        setIsLoading(true)

        const replies = mode === "compare"
            ? await Promise.all(ALL_LEVELS.map(level => askAssistant(question, level, [])))
            : [await askAssistant(question, mode, history)]

        setMessages(prev => [...prev, ...replies])
        setIsLoading(false)
    }

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault()
            handleSubmit()
        }
    }

    const handleCopy = (text: string) => {
        navigator.clipboard.writeText(text)
    }

    const healthy = health?.status === "ok"

    return (
        <div className="h-[calc(100vh-4rem)] flex flex-col">
            {/* En-tête */}
            <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
                <div className="flex items-center gap-4">
                    <div className="p-3 rounded-2xl bg-gradient-to-br from-purple-500/20 to-pink-500/20 border border-purple-500/30">
                        <Bot className="w-8 h-8 text-purple-400" />
                    </div>
                    <div>
                        <h1 className="text-2xl font-bold text-white">Assistant Worthy</h1>
                        <p className="text-sm text-zinc-500 flex items-center gap-2">
                            <span
                                className={cn(
                                    "inline-block w-2 h-2 rounded-full",
                                    health === null ? "bg-zinc-600" : healthy ? "bg-emerald-400" : "bg-red-400"
                                )}
                            />
                            {health === null
                                ? "Connexion à l'assistant…"
                                : healthy
                                    ? `Épargne et placements · ${health.model}`
                                    : "Assistant Python hors ligne"}
                        </p>
                    </div>
                </div>

                <div className="flex flex-wrap items-center gap-3">
                    <div className="flex p-1 rounded-xl bg-white/5 border border-white/10" role="radiogroup" aria-label="Niveau">
                        {LEVELS.map(l => (
                            <button
                                key={String(l.value)}
                                role="radio"
                                aria-checked={mode === l.value}
                                aria-label={`${l.label} : ${l.hint}`}
                                onClick={() => setMode(l.value)}
                                title={l.hint}
                                className={cn(
                                    "px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-wider transition-all",
                                    mode === l.value
                                        ? "bg-purple-600 text-white shadow"
                                        : "text-zinc-400 hover:text-white"
                                )}
                            >
                                {l.label}
                            </button>
                        ))}
                    </div>
                    {messages.length > 0 && (
                            <button
                                onClick={() => setMessages([])}
                                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white/5 border border-white/10 text-zinc-400 hover:text-white hover:bg-white/10 transition-all text-sm"
                            >
                                <Trash2 className="w-4 h-4" />
                                Nouvelle conversation
                            </button>
                    )}
                </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto rounded-2xl bg-black/20 border border-white/5 p-6 space-y-6">
                {messages.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-center">
                        <div className="p-6 rounded-3xl bg-gradient-to-br from-purple-500/10 to-pink-500/10 border border-purple-500/20 mb-6">
                            <Bot className="w-16 h-16 text-purple-400" />
                        </div>
                        <h2 className="text-xl font-bold text-white mb-2">Comprendre l’épargne et les placements</h2>
                        <p className="text-zinc-500 max-w-lg mb-2">
                            Livrets, PEA, assurance vie, PER, épargne salariale et leur fiscalité.
                            Dès le niveau 1, chaque réponse cite les fiches officielles de service-public.fr ;
                            au niveau 2, l&apos;agent peut aussi consulter les cours et préparer un ordre, que vous seul confirmez.
                        </p>
                        <p className="text-zinc-600 text-xs max-w-lg mb-8">
                            Assistant pédagogique : pas de conseil personnalisé ni de prédiction de marché.
                        </p>
                        {!healthy && health !== null && (
                            <p className="mb-6 text-sm text-red-300 font-mono">
                                assistant/.venv/bin/python -m assistant serve
                            </p>
                        )}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl">
                            {SUGGESTED_QUESTIONS.map((question) => (
                                <button
                                    key={question}
                                    onClick={() => setInput(question)}
                                    className="p-4 rounded-xl bg-white/5 border border-white/10 text-left text-sm text-zinc-300 hover:bg-white/10 hover:border-purple-500/30 transition-all"
                                >
                                    {question}
                                </button>
                            ))}
                        </div>
                    </div>
                ) : (
                    <>
                        <AnimatePresence>
                            {messages.map((message) => (
                                <MessageBubble
                                    key={message.id}
                                    message={message}
                                    onCopy={handleCopy}
                                />
                            ))}
                        </AnimatePresence>

                        {isLoading && (
                            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex gap-4">
                                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500/20 to-pink-500/20 border border-purple-500/30 flex items-center justify-center">
                                    <Loader2 className="w-5 h-5 text-purple-400 animate-spin" />
                                </div>
                                <div className="bg-white/[0.03] border border-white/10 rounded-2xl px-5 py-4">
                                    <div className="flex gap-1">
                                        <span className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                                        <span className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                                        <span className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                                    </div>
                                </div>
                            </motion.div>
                        )}
                        <div ref={messagesEndRef} />
                    </>
                )}
            </div>

            {/* Saisie */}
            <div className="mt-4">
                <form onSubmit={handleSubmit} className="relative">
                    <textarea
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={handleKeyDown}
                        placeholder="Pose une question sur l'épargne ou les placements… (Entrée pour envoyer)"
                        rows={2}
                        className="w-full px-6 py-4 pr-16 bg-white/5 border border-white/10 rounded-2xl text-white placeholder-zinc-500 focus:outline-none focus:border-purple-500/50 focus:bg-white/[0.07] transition-all resize-none"
                    />
                    <button
                        type="submit"
                        disabled={!input.trim() || isLoading}
                        aria-label="Envoyer"
                        className={cn(
                            "absolute right-3 bottom-3 p-3 rounded-xl transition-all",
                            input.trim() && !isLoading
                                ? "bg-purple-600 hover:bg-purple-500 text-white"
                                : "bg-white/5 text-zinc-600 cursor-not-allowed"
                        )}
                    >
                        {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
                    </button>
                </form>
            </div>
        </div>
    )
}
