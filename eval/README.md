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

## Journal des ajouts

Aucun ajout à ce jour.
