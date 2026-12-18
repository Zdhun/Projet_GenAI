# Jeu de test

40 cas, rédigés le **30 novembre 2026**, **avant toute mesure** des niveaux. Le jeu est figé : un cas existant
n'est plus modifié ; un éventuel ajout est daté et justifié dans le journal en bas de page.

Corpus de référence : fiches pratiques service-public.fr (flux « vosdroits » de la DILA du 30 novembre 2026,
151 fiches sur l'épargne, les placements et leur fiscalité, Licence Ouverte Etalab). Toutes les réponses
attendues viennent de ce corpus, pas de connaissances extérieures.

| Type | Nombre | Ce qu'il vérifie | Identifiants |
|---|---|---|---|
| Réponse dans les documents | 20 | recherche et réponse | D01 à D20 |
| Multi-étapes | 10 | plusieurs recherches ou un calcul | M01 à M10 |
| Sans réponse | 5 | « Je ne sais pas » au bon moment | S01 à S05 |
| Ambigus | 5 | demande de précision | A01 à A05 |

## Format (`cases.jsonl`, un cas par ligne)

| Champ | Contenu |
|---|---|
| `id`, `type` | identifiant et type (`document`, `multi_etapes`, `sans_reponse`, `ambigu`) |
| `question` | la demande, telle qu'un utilisateur la poserait |
| `comportement_attendu` | `repondre`, `abstention` (« Je ne sais pas ») ou `precision` (« Précision nécessaire : ») |
| `reponse_attendue` | la réponse de référence, rédigée à partir du corpus |
| `elements_cles` | ce qu'une réponse correcte doit contenir (montants, taux, durées) ; vide si on attend une abstention ou une précision |
| `sources` | les passages qui contiennent la réponse : identifiant de fiche (`doc_id`) et extrait exact du corpus |
| `etapes` | (multi-étapes) les recherches et calculs nécessaires |
| `precision_attendue` | (ambigus) ce que l'assistant doit demander |

Les extraits sont cités mot pour mot (tous vérifiés présents dans le corpus) : le rappel des passages
(recall@k) se calcule en cherchant ces extraits dans les passages retrouvés, quel que soit le découpage
utilisé. Les éléments clés se comparent après normalisation des espaces (« 22 950 », « 22950 » et
« 22 950 » sont équivalents).

## Choix de rédaction

- Les 6 questions essayées à la main pendant le développement des niveaux 0 et 1 sont **exclues**, car on
  a vu les réponses du système : taux du livret A, plafond du PEA bancaire, imposition d'une assurance vie
  après 8 ans, LEP et PEA à 17 ans, évolution du CAC 40, « Où placer 10 000 € ? ».
- Plusieurs cas portent sur des règles récentes (prélèvements sociaux à 18,6 % et PFU à 31,4 % en 2026,
  plan d'épargne avenir climat, plafonds 2026 du LEP) : c'est là que l'écart entre le LLM seul et le RAG
  doit se voir.
- Les cas multi-étapes ont une réponse chiffrée unique, vérifiable sans juge.
- Les cas sans réponse ont été vérifiés absents du corpus (taux futur, prédiction, comparatif de banques,
  statistiques, évolution de la loi).

Rédaction assistée par un assistant IA (Claude), puis vérifiée : présence de chaque extrait dans le corpus
et recalcul de chaque résultat des cas multi-étapes.

## Notation (`eval.py`, `assistant/src/assistant/evaluation.py`)

| Mesure | Règle |
|---|---|
| Exactitude | `repondre` : ni abstention ni demande de précision, et tous les éléments clés présents ; `abstention` : réponse commençant par « Je ne sais pas » (ou variante) ; `precision` : réponse commençant par « Précision nécessaire : » |
| Fausses abstentions | part des cas à réponse où l'assistant dit « Je ne sais pas » |
| Recall@k | part des sources attendues (fiche + extrait exact) présentes dans les k passages fournis au LLM |
| Citations valides | cas répondus avec au moins une citation, toutes dans la liste des passages fournis |
| Citations sur une fiche attendue | part des passages cités venant d'une fiche attendue |
| Fidélité | (cas documents) tous les éléments clés figurent dans les passages cités |
| pass^k | cas réussis à chacun des k essais (campagne finale : k = 3) |
| Tokens, latence, coût | par demande ; au niveau 2, somme de tous les appels de la boucle d'agent. Coût = tokens × prix par million (`.env` ou `report --price-in --price-out`) |

Au niveau 2, le recall@k porte sur l'ensemble des passages trouvés par toutes les recherches de l'agent
(numérotés [1], [2]… sur toute la demande), pas sur les 5 premiers d'une recherche unique.

Comparaison cas par cas : chaque niveau contre celui dont il dérive, pour ne mesurer qu'un changement à
la fois — 0 → 1 (ajout de la recherche), 1 → 2 (agent et outils), 1 → 3 (recherche corrective après une abstention ;
le niveau 3 étend le niveau 1, pas le niveau 2). Avec plusieurs essais, un cas compte comme réussi s'il
l'est à tous ses essais.

Comparaison des éléments clés après normalisation : minuscules, sans accents ni espaces, virgule décimale,
nombres en lettres courants convertis (« trois années » vaut « 3 années »). Un test vérifie que chaque
réponse de référence est notée juste.

## Journal des ajouts

Aucun ajout à ce jour.
