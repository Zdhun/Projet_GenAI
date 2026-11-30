# Worthy : assistant pédagogique épargne et investissement

Projet « Un système génératif qui se mesure » (IA générative, parcours Texte).
L'assistant explique les placements des particuliers en France (livrets, PEA, assurance vie,
PER, épargne salariale) et leur fiscalité, sans conseil personnalisé ni prédiction de marché.

| Niveau | Contenu | État |
|---|---|---|
| 0 | LLM seul, prompt système commun | fait |
| 1 | RAG : BM25 + embeddings, fusion RRF, passages numérotés, citations, « Je ne sais pas » | fait |
| 2 | Agent outillé (≥ 3 outils, confirmation avant action irréversible) | à faire |
| 3 | Extension | à faire |

## Structure

```
assistant/            code Python des niveaux (paquet `assistant`)
  src/assistant/
    corpus.py         téléchargement et lecture des fiches service-public.fr
    rag/              text.py, bm25.py et fusion.py (écrits sans bibliothèque), chunking.py, dense.py, retriever.py
    prompts.py        prompt système unique, partagé par tous les niveaux
    llm.py            client compatible OpenAI (OpenAI, Groq ou Ollama) : texte, tokens, latence
    levels.py         Level0, Level1 -> Answer (texte, citations, abstention, tokens, latence)
    cli.py            ligne de commande
  tests/              tests unitaires (pytest)
eval/                 jeu de test : 40 cas figés avant toute mesure (voir eval/README.md)
data/
  corpus/fiches.jsonl corpus nettoyé (versionné)
  raw/, index/        téléchargements et index (reconstruits, non versionnés)
```

## Installation

```bash
python3 -m venv assistant/.venv
assistant/.venv/bin/pip install -e "assistant[dev]"
cp .env.example .env   # puis renseigner la clé du fournisseur choisi
```

## Commandes

```bash
assistant/.venv/bin/python -m assistant corpus                       # (re)construit le corpus
assistant/.venv/bin/python -m assistant index                        # passages + embeddings (1re fois : télécharge le modèle e5)
assistant/.venv/bin/python -m assistant search "plafond du PEA"      # recherche seule, sans LLM
assistant/.venv/bin/python -m assistant ask "plafond du PEA" -l 0    # niveau 0
assistant/.venv/bin/python -m assistant ask "plafond du PEA" -l 1    # niveau 1 (--mode bm25|dense|hybrid, -k 5, --json)
assistant/.venv/bin/python -m pytest assistant                       # tests
```

## Données

- **Fiches pratiques service-public.fr** (flux « vosdroits » de la DILA, lecomarquage.service-public.fr),
  Licence Ouverte Etalab. 151 fiches retenues dans 10 dossiers (épargne, assurance vie, épargne salariale,
  impôt sur le revenu, prélèvements sociaux, IFI, successions, comptes bancaires), environ 238 000 mots,
  découpées en 2 751 passages d'au plus 220 mots. Date du flux : 30 novembre 2026.
- **Embeddings** : `intfloat/multilingual-e5-small`, calculés en local sur CPU (MIT).

## Choix communs à tous les niveaux

- Même LLM et même prompt système (`prompts.SYSTEM_PROMPT`) ; seul le message utilisateur change.
- Le LLM commence par « Je ne sais pas » quand il lui manque l'information, et par « Précision nécessaire : »
  quand la demande est ambiguë : l'abstention et la demande de précision se mesurent sans juge.
- Température 0 et graine fixe quand le modèle les accepte.
