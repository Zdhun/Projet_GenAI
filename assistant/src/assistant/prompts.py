"""Prompt système UNIQUE, partagé par tous les niveaux (exigence du sujet : même LLM,
même prompt système). Seul le message utilisateur change : au niveau 1 il contient
les passages numérotés en plus de la question.
"""

from __future__ import annotations

from .rag.retriever import Hit

SYSTEM_PROMPT = """Tu es Worthy, un assistant pédagogique sur l'épargne et l'investissement des particuliers en France.

Règles :
1. Tu expliques le fonctionnement des placements (livrets, PEA, assurance vie, PER, épargne salariale, comptes…) et leur fiscalité. Tu ne donnes ni conseil d'investissement personnalisé (« achète X », « vends Y ») ni prédiction sur l'évolution des marchés.
2. Réponds en français, de façon concise et précise : chiffres, plafonds, taux, durées et conditions.
3. Si des passages numérotés [1], [2]… te sont fournis, appuie-toi uniquement sur eux et indique après chaque information le ou les numéros des passages qui la justifient, par exemple [2] ou [1][3].
4. Si tu ne disposes pas de l'information nécessaire pour répondre avec certitude, commence ta réponse par « Je ne sais pas » puis dis brièvement ce qui manque. Ne cite aucun passage pour justifier une information absente.
5. Si la demande est ambiguë ou si la réponse dépend de la situation de la personne (objectif, horizon, âge, revenus, produit visé…), commence ta réponse par « Précision nécessaire : » puis pose une seule question courte."""

ABSTAIN_PREFIX = "je ne sais pas"
CLARIFY_PREFIX = "précision nécessaire"


def format_passages(hits: list[Hit]) -> str:
    blocks = []
    for hit in hits:
        c = hit.chunk
        blocks.append(
            f"[{hit.rank}] {c.title} — {c.section} (service-public.fr {c.doc_id}, mis à jour le {c.modified})\n"
            + c.text.split("\n", 1)[-1]
        )
    return "\n\n".join(blocks)


def level0_messages(question: str, history: list[dict] | None = None) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        *(history or []),
        {"role": "user", "content": question},
    ]


def level1_messages(
    question: str, hits: list[Hit], history: list[dict] | None = None
) -> list[dict]:
    if hits:
        content = f"Passages :\n\n{format_passages(hits)}\n\nQuestion : {question}"
    else:
        content = f"Passages : aucun passage trouvé.\n\nQuestion : {question}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        *(history or []),
        {"role": "user", "content": content},
    ]


def reformulation_messages(question: str, hits: list[Hit]) -> list[dict]:
    """Niveau 3 : après une abstention, demande au LLM de nouvelles requêtes de recherche."""
    seen = "\n".join(f"- {h.chunk.title} — {h.chunk.section}" for h in hits) or "- aucun"
    content = (
        "Les passages trouvés ne suffisaient pas pour répondre à la question ci-dessous.\n"
        f"Passages déjà trouvés :\n{seen}\n\n"
        "Propose de 1 à 3 nouvelles requêtes de recherche dans les fiches service-public.fr pour trouver "
        "l'information manquante : courtes (mots-clés), une par sous-question si la question en contient "
        "plusieurs, avec le vocabulaire officiel (nom du produit, du dispositif, de l'impôt). Réponds "
        "uniquement par les requêtes, une par ligne, sans numéro ni commentaire.\n\n"
        f"Question : {question}"
    )
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": content}]
