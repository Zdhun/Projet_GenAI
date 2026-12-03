from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Callable

from .config import REPO_ROOT
from .rag.retriever import Hit, Retriever

COURS_FILE = REPO_ROOT / "data" / "marche" / "cours.json"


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


def build_tools(
    retriever: Retriever | None = None,
    cours_path: Path = COURS_FILE,
    portfolio_state: dict | None = None,
) -> tuple[list[AgentTool], list[Hit]]:
    market = load_cours(cours_path)
    date_cours = market.get("date_cours", "2026-11-27")
    instruments = market.get("instruments", [])
    collected_hits: list[Hit] = []

    state = portfolio_state if portfolio_state is not None else {
        "liquidites_eur": 10000.0,
        "enveloppe_defaut": "CTO",
        "positions": {},  # symbole -> {"quantite": float, "pru_eur": float, "enveloppe": str}
        "ordres": [],
    }

    def rechercher_fiches(query: str, k: int = 5) -> dict:
        if retriever is None:
            return {"passages": []}
        hits = retriever.search(query, k=k, mode="hybrid")
        collected_hits.extend(hits)
        return {
            "passages": [
                {
                    "rank": h.rank,
                    "id": h.chunk.id,
                    "doc_id": h.chunk.doc_id,
                    "title": h.chunk.title,
                    "section": h.chunk.section,
                    "url": h.chunk.url,
                    "extrait": h.chunk.text[:700],
                }
                for h in hits
            ]
        }

    def consulter_cours(recherche: str) -> dict:
        q = recherche.strip().lower()
        matches = [
            inst
            for inst in instruments
            if q in inst["symbole"].lower()
            or q in inst["nom"].lower()
            or q in inst["type"].lower()
        ]
        return {
            "date_cours": date_cours,
            "devise": market.get("devise", "EUR"),
            "instruments": matches,
        }

    def consulter_portefeuille() -> dict:
        positions_detaillees = []
        valeur_titres = 0.0
        for sym, pos in state["positions"].items():
            inst = next((i for i in instruments if i["symbole"] == sym), None)
            cours_actuel = float(inst["cours"]) if inst else float(pos["pru_eur"])
            val = round(pos["quantite"] * cours_actuel, 2)
            valeur_titres += val
            positions_detaillees.append({
                "symbole": sym,
                "nom": inst["nom"] if inst else sym,
                "quantite": pos["quantite"],
                "pru_eur": pos["pru_eur"],
                "cours_2026_11_27": cours_actuel,
                "valeur_eur": val,
                "enveloppe": pos.get("enveloppe", "CTO"),
            })
        liq = round(float(state["liquidites_eur"]), 2)
        return {
            "date_cours": date_cours,
            "liquidites_eur": liq,
            "valeur_positions_eur": round(valeur_titres, 2),
            "valeur_totale_eur": round(liq + valeur_titres, 2),
            "positions": positions_detaillees,
            "nb_ordres": len(state["ordres"]),
        }

    def passer_ordre(
        symbole: str,
        sens: str,
        quantite: float,
        enveloppe: str = "CTO",
        confirme: bool = False,
    ) -> dict:
        sens_norm = sens.strip().lower()
        if sens_norm not in ("achat", "vente", "buy", "sell"):
            return {"statut": "erreur", "erreur": "Sens invalide : utiliser 'achat' ou 'vente'."}
        if sens_norm == "buy":
            sens_norm = "achat"
        if sens_norm == "sell":
            sens_norm = "vente"
        if quantite <= 0:
            return {"statut": "erreur", "erreur": "La quantité doit être supérieure à 0."}

        inst = next(
            (i for i in instruments if i["symbole"].lower() == symbole.strip().lower()),
            None,
        )
        if inst is None:
            return {"statut": "erreur", "erreur": f"Symbole inconnu dans cours.json : {symbole}"}

        env = enveloppe.strip().upper()
        if env == "PEA" and not inst.get("eligible_pea", False):
            return {
                "statut": "refuse",
                "raison": f"{inst['symbole']} ({inst['nom']}) n'est pas éligible au PEA.",
            }

        cours = float(inst["cours"])
        montant = round(cours * quantite, 2)

        if not confirme:
            return {
                "statut": "confirmation_requise",
                "irreversible": True,
                "recapitulatif": {
                    "symbole": inst["symbole"],
                    "nom": inst["nom"],
                    "sens": sens_norm,
                    "quantite": quantite,
                    "enveloppe": env,
                    "cours_eur": cours,
                    "date_cours": date_cours,
                    "montant_estime_eur": montant,
                    "liquidites_actuelles_eur": round(float(state["liquidites_eur"]), 2),
                },
                "message": (
                    "Action irréversible : demande une confirmation explicite avant exécution "
                    f"({sens_norm} de {quantite} {inst['symbole']} à {cours} € sur {env}, "
                    f"soit {montant} € au {date_cours})."
                ),
            }

        if sens_norm == "achat":
            if float(state["liquidites_eur"]) < montant:
                return {
                    "statut": "erreur",
                    "erreur": "Liquidités insuffisantes dans le portefeuille de démonstration.",
                }
            state["liquidites_eur"] = round(float(state["liquidites_eur"]) - montant, 2)
            pos = state["positions"].get(inst["symbole"], {"quantite": 0.0, "pru_eur": cours, "enveloppe": env})
            old_q = float(pos["quantite"])
            new_q = old_q + quantite
            new_pru = round(((old_q * float(pos["pru_eur"])) + montant) / new_q, 4) if new_q else cours
            state["positions"][inst["symbole"]] = {"quantite": new_q, "pru_eur": new_pru, "enveloppe": env}
        else:
            pos = state["positions"].get(inst["symbole"])
            if not pos or float(pos["quantite"]) < quantite:
                return {"statut": "erreur", "erreur": "Quantité insuffisante en position pour vendre."}
            new_q = round(float(pos["quantite"]) - quantite, 6)
            state["liquidites_eur"] = round(float(state["liquidites_eur"]) + montant, 2)
            if new_q == 0:
                state["positions"].pop(inst["symbole"], None)
            else:
                pos["quantite"] = new_q

        ordre = {
            "symbole": inst["symbole"],
            "nom": inst["nom"],
            "sens": sens_norm,
            "quantite": quantite,
            "enveloppe": env,
            "cours_eur": cours,
            "date_cours": date_cours,
            "montant_eur": montant,
            "origine": "agent",
        }
        state["ordres"].append(ordre)
        return {"statut": "execute", "ordre": ordre, "liquidites_eur": state["liquidites_eur"]}

    tools = [
        AgentTool(
            name="rechercher_fiches",
            description="Recherche dans les fiches service-public.fr (épargne, fiscalité, PEA, assurance vie, livrets).",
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
            description="Consulte les cours figés du 27/11/2026 et l'éligibilité PEA des instruments du marché pédagogique.",
            parameters={
                "type": "object",
                "properties": {"recherche": {"type": "string"}},
                "required": ["recherche"],
            },
            fn=consulter_cours,
        ),
        AgentTool(
            name="consulter_portefeuille",
            description="Consulte les liquidités, positions et ordres du portefeuille fictif de démonstration.",
            parameters={"type": "object", "properties": {}},
            fn=consulter_portefeuille,
        ),
        AgentTool(
            name="passer_ordre",
            description="Prépare ou exécute un ordre d'achat ou de vente irréversible. Toujours appeler avec confirme=false d'abord.",
            parameters={
                "type": "object",
                "properties": {
                    "symbole": {"type": "string"},
                    "sens": {"type": "string", "enum": ["achat", "vente"]},
                    "quantite": {"type": "number"},
                    "enveloppe": {"type": "string", "enum": ["PEA", "CTO"], "default": "CTO"},
                    "confirme": {"type": "boolean", "default": False},
                },
                "required": ["symbole", "sens", "quantite"],
            },
            fn=passer_ordre,
            irreversible=True,
        ),
    ]
    return tools, collected_hits