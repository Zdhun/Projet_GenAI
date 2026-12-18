"""Outils de l'agent (niveau 2) et exécution des ordres confirmés par l'utilisateur.

L'agent dispose de quatre outils : rechercher_fiches (la recherche du niveau 1), consulter_cours,
consulter_portefeuille et passer_ordre. Passer un ordre est une action irréversible : l'outil
de l'agent ne fait que la **préparer** (récapitulatif, statut « confirmation_requise »). Le LLM n'a
aucun moyen de l'exécuter. Seule `executer_ordre` l'exécute, et elle n'est appelée qu'après une
confirmation explicite de l'utilisateur : clic sur « Confirmer l'ordre » dans le site, réponse « o »
dans le terminal, ou champ `confirmed_order` de l'API.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable

from .config import REPO_ROOT
from .rag.retriever import Hit, Retriever

COURS_FILE = REPO_ROOT / "data" / "marche" / "cours.json"
MAX_SEARCH_K = 10


@dataclass
class AgentTool:
    name: str
    description: str
    parameters: dict
    fn: Callable[..., dict]
    irreversible: bool = False

    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


def load_cours(path: Path = COURS_FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def new_portfolio_state(liquidites_eur: float | None = 10000.0) -> dict:
    """Portefeuille fictif. `liquidites_eur=None` : liquidités non suivies (portefeuille du site)."""
    return {"liquidites_eur": liquidites_eur, "positions": {}, "ordres": []}


def _position_key(enveloppe: str, symbole: str) -> str:
    return f"{enveloppe}:{symbole}"


def preparer_ordre(
    state: dict,
    market: dict,
    symbole: str,
    sens: str,
    quantite: float,
    enveloppe: str = "CTO",
) -> dict:
    """Vérifie un ordre et renvoie son récapitulatif, sans rien modifier."""
    sens_norm = {"buy": "achat", "sell": "vente"}.get(sens.strip().lower(), sens.strip().lower())
    if sens_norm not in ("achat", "vente"):
        return {"statut": "erreur", "erreur": "Sens invalide : utiliser 'achat' ou 'vente'."}
    try:
        quantite = float(quantite)
    except (TypeError, ValueError):
        return {"statut": "erreur", "erreur": "Quantité illisible."}
    if quantite < 1 or quantite != int(quantite):
        return {"statut": "erreur", "erreur": "La quantité doit être un nombre entier d'au moins 1 titre."}
    quantite = int(quantite)

    env = enveloppe.strip().upper()
    if env not in ("PEA", "CTO"):
        return {"statut": "erreur", "erreur": "Enveloppe invalide : utiliser 'PEA' ou 'CTO'."}

    inst = next(
        (i for i in market.get("instruments", []) if i["symbole"].lower() == symbole.strip().lower()),
        None,
    )
    if inst is None:
        return {"statut": "erreur", "erreur": f"Symbole inconnu du marché pédagogique : {symbole}"}
    if env == "PEA" and not inst.get("eligible_pea", False):
        return {
            "statut": "refuse",
            "raison": f"{inst['symbole']} ({inst['nom']}) n'est pas éligible au PEA.",
        }

    cours = float(inst["cours"])
    montant = round(cours * quantite, 2)
    liquidites = state.get("liquidites_eur")
    if sens_norm == "achat" and liquidites is not None and float(liquidites) < montant:
        return {"statut": "erreur", "erreur": "Liquidités insuffisantes dans le portefeuille de démonstration."}
    if sens_norm == "vente":
        detenu = state["positions"].get(_position_key(env, inst["symbole"]), {}).get("quantite", 0)
        if detenu < quantite:
            return {
                "statut": "erreur",
                "erreur": f"Vous ne détenez que {detenu:g} titre(s) {inst['symbole']} sur le {env}.",
            }

    date_cours = market.get("date_cours", "")
    ordre = {
        "symbole": inst["symbole"],
        "nom": inst["nom"],
        "sens": sens_norm,
        "quantite": quantite,
        "enveloppe": env,
        "cours_eur": cours,
        "date_cours": date_cours,
        "montant_estime_eur": montant,
    }
    return {
        "statut": "confirmation_requise",
        "irreversible": True,
        "ordre": ordre,
        "message": (
            f"Action irréversible, non exécutée : {sens_norm} de {quantite} {inst['symbole']} "
            f"à {cours} € sur {env}, soit {montant} € (cours du {date_cours}). "
            "L'utilisateur doit la confirmer lui-même dans l'interface."
        ),
    }


def executer_ordre(
    state: dict,
    symbole: str,
    sens: str,
    quantite: float,
    enveloppe: str = "CTO",
    cours_path: Path = COURS_FILE,
) -> dict:
    """Exécute un ordre **confirmé par l'utilisateur**. Jamais exposé au LLM."""
    prep = preparer_ordre(state, load_cours(cours_path), symbole, sens, quantite, enveloppe)
    if prep["statut"] != "confirmation_requise":
        return prep
    o = prep["ordre"]
    key = _position_key(o["enveloppe"], o["symbole"])
    montant = o["montant_estime_eur"]

    if o["sens"] == "achat":
        if state.get("liquidites_eur") is not None:
            state["liquidites_eur"] = round(float(state["liquidites_eur"]) - montant, 2)
        pos = state["positions"].get(key, {"symbole": o["symbole"], "enveloppe": o["enveloppe"],
                                           "quantite": 0, "pru_eur": o["cours_eur"]})
        new_q = pos["quantite"] + o["quantite"]
        pos["pru_eur"] = round((pos["quantite"] * pos["pru_eur"] + montant) / new_q, 4)
        pos["quantite"] = new_q
        state["positions"][key] = pos
    else:
        if state.get("liquidites_eur") is not None:
            state["liquidites_eur"] = round(float(state["liquidites_eur"]) + montant, 2)
        pos = state["positions"][key]
        pos["quantite"] -= o["quantite"]
        if pos["quantite"] <= 0:
            state["positions"].pop(key)

    executed = {**{k: v for k, v in o.items() if k != "montant_estime_eur"},
                "montant_eur": montant, "origine": "agent"}
    state["ordres"].append(executed)
    return {"statut": "execute", "ordre": executed, "liquidites_eur": state.get("liquidites_eur")}


def build_tools(
    retriever: Retriever | None = None,
    cours_path: Path = COURS_FILE,
    portfolio_state: dict | None = None,
) -> tuple[list[AgentTool], list[Hit]]:
    """Outils d'une demande. Les passages trouvés sont numérotés [1], [2]… sur toute la demande :
    une deuxième recherche continue la numérotation, pour que chaque citation désigne un seul passage."""
    market = load_cours(cours_path)
    date_cours = market.get("date_cours", "")
    instruments = market.get("instruments", [])
    state = portfolio_state if portfolio_state is not None else new_portfolio_state()
    collected_hits: list[Hit] = []
    numbers: dict[str, int] = {}

    def rechercher_fiches(query: str, k: int = 5) -> dict:
        if retriever is None:
            return {"passages": []}
        k = max(1, min(int(k), MAX_SEARCH_K))
        passages = []
        for h in retriever.search(query, k=k, mode="hybrid"):
            n = numbers.get(h.chunk.id)
            if n is None:
                n = numbers[h.chunk.id] = len(numbers) + 1
                collected_hits.append(replace(h, rank=n))
            passages.append({
                "numero": n,
                "doc_id": h.chunk.doc_id,
                "titre": h.chunk.title,
                "section": h.chunk.section,
                "extrait": h.chunk.text.split("\n", 1)[-1][:700],
            })
        return {"passages": passages}

    def consulter_cours(recherche: str) -> dict:
        q = recherche.strip().lower()
        matches = [
            inst for inst in instruments
            if q in inst["symbole"].lower() or q in inst["nom"].lower() or q in inst["type"].lower()
        ]
        return {"date_cours": date_cours, "devise": market.get("devise", "EUR"), "instruments": matches}

    def consulter_portefeuille() -> dict:
        positions = []
        valeur_titres = 0.0
        for pos in state["positions"].values():
            inst = next((i for i in instruments if i["symbole"] == pos["symbole"]), None)
            cours = float(inst["cours"]) if inst else float(pos["pru_eur"])
            valeur = round(pos["quantite"] * cours, 2)
            valeur_titres += valeur
            positions.append({
                "symbole": pos["symbole"],
                "nom": inst["nom"] if inst else pos["symbole"],
                "enveloppe": pos["enveloppe"],
                "quantite": pos["quantite"],
                "pru_eur": pos["pru_eur"],
                "cours_eur": cours,
                "valeur_eur": valeur,
            })
        liq = state.get("liquidites_eur")
        return {
            "date_cours": date_cours,
            "liquidites_eur": None if liq is None else round(float(liq), 2),
            "valeur_positions_eur": round(valeur_titres, 2),
            "positions": positions,
            "derniers_ordres": state["ordres"][-5:],
        }

    def passer_ordre(symbole: str, sens: str, quantite: float, enveloppe: str = "CTO") -> dict:
        return preparer_ordre(state, market, symbole, sens, quantite, enveloppe)

    tools = [
        AgentTool(
            name="rechercher_fiches",
            description=(
                "Recherche dans les fiches service-public.fr (épargne, fiscalité, PEA, assurance vie, "
                "livrets). Chaque passage porte un numéro : cite-le sous la forme [n]. Fais une "
                "recherche par sous-question si la demande en contient plusieurs."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "k": {"type": "integer", "default": 5},
                },
                "required": ["query"],
            },
            fn=rechercher_fiches,
        ),
        AgentTool(
            name="consulter_cours",
            description=(
                "Consulte les cours figés du marché pédagogique (clôture du "
                f"{date_cours}) et l'éligibilité PEA des instruments."
            ),
            parameters={
                "type": "object",
                "properties": {"recherche": {"type": "string"}},
                "required": ["recherche"],
            },
            fn=consulter_cours,
        ),
        AgentTool(
            name="consulter_portefeuille",
            description="Consulte les positions, liquidités et derniers ordres du portefeuille fictif de démonstration.",
            parameters={"type": "object", "properties": {}},
            fn=consulter_portefeuille,
        ),
        AgentTool(
            name="passer_ordre",
            description=(
                "Prépare un ordre d'achat ou de vente sur le portefeuille fictif. Action irréversible : "
                "l'outil ne l'exécute jamais, il renvoie un récapitulatif que l'utilisateur doit "
                "confirmer lui-même dans l'interface. Présente ce récapitulatif et demande-lui de confirmer."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "symbole": {"type": "string"},
                    "sens": {"type": "string", "enum": ["achat", "vente"]},
                    "quantite": {"type": "integer", "minimum": 1},
                    "enveloppe": {"type": "string", "enum": ["PEA", "CTO"], "default": "CTO"},
                },
                "required": ["symbole", "sens", "quantite"],
            },
            fn=passer_ordre,
            irreversible=True,
        ),
    ]
    return tools, collected_hits
