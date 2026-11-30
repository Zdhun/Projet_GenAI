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
    api.py            API HTTP (FastAPI) utilisée par le site : POST /ask, GET /health
    cli.py            ligne de commande
  tests/              tests unitaires (pytest)
eval/                 jeu de test : 40 cas figés avant toute mesure (voir eval/README.md)
data/
  corpus/fiches.jsonl corpus nettoyé (versionné)
  marche/cours.json   marché pédagogique figé (cours du 27/11/2026), partagé par le site et l'agent
  raw/, index/        téléchargements et index (reconstruits, non versionnés)
web/                  site Next.js de démonstration (repris de github.com/elishab60/financial-tracking, réduit au sujet)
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

## Évaluation

```bash
assistant/.venv/bin/python eval/eval.py run --levels 0 1 --trials 1   # ajoute les essais à eval/results.csv
assistant/.venv/bin/python eval/eval.py report                        # recalcule tous les chiffres -> eval/resultats.md
```

- `eval/results.csv` : une ligne par essai (niveau × cas × essai), avec date, graine, modèle et commit git.
- `report` recalcule chaque chiffre du rapport depuis ce fichier, sans rappeler le LLM : exactitude par type de
  cas, fausses abstentions, recall@k, citations, fidélité, tokens, latence, coût, cas améliorés ou dégradés
  d'un niveau à l'autre, et la liste des échecs pour l'analyse d'erreurs.
- Notation automatique, sans juge LLM (`assistant/src/assistant/evaluation.py`, règles dans `eval/README.md`).

## Le site de démonstration

Le site sert à **montrer** le système (la vidéo), pas à le noter. Deux pages :

- **Assistant** : une question, le niveau choisi (0, 1) ou « Comparer » (la même question aux deux niveaux).
  Chaque réponse affiche ses citations cliquables (passage et lien vers la fiche), l'abstention ou la
  demande de précision, les tokens et la latence.
- **Portefeuille** : le portefeuille fictif du compte de démo, terrain de l'agent du niveau 2. On peut y passer
  un ordre au cours figé : récapitulatif puis **confirmation obligatoire** avant enregistrement (action
  irréversible). L'historique indique l'origine de chaque ordre (démo, manuel, agent).

Prérequis : Node 20+, Docker Desktop démarré (base Supabase locale).

```bash
cd web && npm install
npm run db:start      # base Supabase locale : tables + compte et portefeuille de démo
npm run db:env        # écrit web/.env.local à partir de la base locale
cd ..
```

Puis deux terminaux :

```bash
assistant/.venv/bin/python -m assistant serve     # API de l'assistant sur http://127.0.0.1:8765
npm --prefix web run dev                          # site sur http://localhost:3000
```

- Pas d'écran de connexion : le site ouvre d'office la session du compte de démo
  (`web/supabase/seed.sql`, identifiants de test dans `web/.env.example`).
- `npm run db:reset` remet le portefeuille dans l'état de démo, `npm run db:stop` arrête les conteneurs.
- Sans base (Docker éteint), l'assistant fonctionne seul ; le portefeuille indique comment démarrer la base.

## Données

- **Fiches pratiques service-public.fr** (flux « vosdroits » de la DILA, lecomarquage.service-public.fr),
  Licence Ouverte Etalab. 151 fiches retenues dans 10 dossiers (épargne, assurance vie, épargne salariale,
  impôt sur le revenu, prélèvements sociaux, IFI, successions, comptes bancaires), environ 238 000 mots,
  découpées en 2 751 passages d'au plus 220 mots. Date du flux : 30 novembre 2026.
- **Marché pédagogique** (`data/marche/cours.json`) : 14 instruments en euros (7 ETF, 7 actions), cours de
  clôture du 27 novembre 2026 relevés une fois et figés, pour que la démo et l'évaluation de l'agent soient
  reproductibles. Éligibilité au PEA saisie par l'équipe.
- **Embeddings** : `intfloat/multilingual-e5-small`, calculés en local sur CPU (MIT).
- **Portefeuille** : fictif, aucune donnée personnelle.

## Choix communs à tous les niveaux

- Même LLM et même prompt système (`prompts.SYSTEM_PROMPT`) ; seul le message utilisateur change.
- Le LLM commence par « Je ne sais pas » quand il lui manque l'information, et par « Précision nécessaire : »
  quand la demande est ambiguë : l'abstention et la demande de précision se mesurent sans juge.
- Température 0 et graine fixe quand le modèle les accepte.
