# Résultats de la campagne 20261203-120452

Modèle : `gpt-6-luna` (openai) · commit `6fd1766+modifs` · 1 essai(s) par cas · recherche du niveau 1 : hybrid, k = 5

Exactitude notée automatiquement (éléments clés, abstention, demande de précision) : voir eval/README.md.

| Mesure | Niveau 0 · LLM seul | Niveau 1 · RAG | Niveau 2 · Agent outillé | Niveau 3 · Extension ancrage |
|---|---|---|---|---|
| **Exactitude, tous cas** | 30/40 (75 %) | 31/40 (78 %) | 35/40 (88 %) | 30/40 (75 %) |
| — réponse dans les documents | 17/20 (85 %) | 16/20 (80 %) | 18/20 (90 %) | 15/20 (75 %) |
| — multi-étapes | 4/10 (40 %) | 5/10 (50 %) | 8/10 (80 %) | 5/10 (50 %) |
| — sans réponse | 4/5 (80 %) | 5/5 (100 %) | 5/5 (100 %) | 5/5 (100 %) |
| — ambigus | 5/5 (100 %) | 5/5 (100 %) | 4/5 (80 %) | 5/5 (100 %) |
| Fausses abstentions (cas à réponse) | 2/30 (7 %) | 6/30 (20 %) | 2/30 (7 %) | 7/30 (23 %) |
| Recall@k des passages | — | 79 % | 87 % | 79 % |
| Citations valides (cas répondus) | — | 22/24 (92 %) | 26/28 (93 %) | 23/23 (100 %) |
| Citations sur une fiche attendue | — | 95 % | 84 % | 94 % |
| Fidélité aux passages cités (cas documents) | — | 16/18 (89 %) | 15/19 (79 %) | 17/17 (100 %) |
| Tokens par demande (entrée + sortie) | 302 + 425 | 1267 + 197 | 4283 + 134 | 1267 + 194 |
| Latence moyenne / médiane | 4.3 s / 3.6 s | 2.2 s / 1.9 s | 2.8 s / 2.3 s | 2.2 s / 1.9 s |
| Coût total | non renseigné | non renseigné | non renseigné | non renseigné |
| Appels en erreur | 0 | 0 | 0 | 0 |

## Cas par cas : niveau 0 → niveau 1

- améliorés : 8 (D08, D16, D17, M03, M06, M08, M09, S03)
- dégradés : 7 (D03, D05, D07, D19, M01, M02, M07)
- inchangés : 25

## Cas par cas : niveau 1 → niveau 2

- améliorés : 8 (D03, D05, D07, D19, M01, M02, M04, M07)
- dégradés : 4 (A04, D04, D14, M06)
- inchangés : 28

## Cas par cas : niveau 2 → niveau 3

- améliorés : 4 (A04, D04, D14, M06)
- dégradés : 9 (D03, D05, D07, D15, D19, M01, M02, M07, M09)
- inchangés : 27

## Échecs — Niveau 0 · LLM seul (10)

- **D08** (essai 1, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas quel est le taux en vigueur au 3 décembre 2026 : il peut être révisé, et je ne peux pas vérifier les dernières évolutions. Consultez le taux affiché par votre banque ou sur le site officiel Service-Public.fr.
- **D16** (essai 1, attendu : repondre) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le PFU est généralement de **30 %** : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**. Vous pouvez, sous conditions, opter pour l’imposition au barème progressif.
- **D17** (essai 1, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → On doit déclarer et payer l’IFI si la valeur nette taxable du patrimoine immobilier du foyer dépasse **1,3 million d’euros au 1er janvier**. Une fois ce seuil dépassé, le calcul de l’impôt commence à **800 000 €**.
- **M03** (essai 1, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Précision nécessaire : pour quelle année souhaitez-vous le calcul ? Le taux du LDDS peut changer au cours de l’année.
- **M04** (essai 1, attendu : repondre) — J'ai déjà versé 100 000 € sur mon PEA classique. Combien puis-je encore verser au maximum sur un PEA-PME ?
  → Précision nécessaire : avez-vous déjà effectué des versements sur un PEA-PME ?  Le plafond cumulé des versements sur les deux plans est de **225 000 €**. Avec 100 000 € versés sur votre PEA classique, vous pourriez donc verser **jusqu’à 125 000 € sur le PEA-PME**, si vous n’y avez encore rien versé.
- **M05** (essai 1, attendu : repondre) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Précision nécessaire : le RFR de 27 000 € figure-t-il sur votre avis d’impôt 2025, portant sur les revenus de 2024 ?
- **M06** (essai 1, attendu : repondre) — En 2026, je fais une plus-value de 5 000 € en vendant des actions sur un compte-titres. Combien vais-je payer au total avec le prélèvement forfaitaire unique ?
  → Je ne sais pas avec certitude quel taux du PFU s’applique aux plus-values réalisées en 2026. À **30 %**, l’impôt serait de **1 500 €** (12,8 % d’impôt sur le revenu et 17,2 % de prélèvements sociaux). Si le taux applicable est **31,4 %**, il serait de **1 570 €**. Ces calculs supposent que les 5 000…
- **M08** (essai 1, attendu : repondre) — J'ai 24 ans et mon grand-père de 75 ans veut me donner de l'argent. Combien peut-il me donner au maximum sans que je paie de droits ?
  → Précision nécessaire : le plafond dépend des donations déjà faites au cours des 15 dernières années et du type de don. S’agit-il d’un don en argent, sans donation antérieure de votre grand-père durant cette période ?
- **M09** (essai 1, attendu : repondre) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : les versements ont-ils tous été faits depuis le 13 octobre 1998, et l’abattement de 152 500 € n’a-t-il pas déjà été utilisé pour d’autres contrats de cet assuré ?
- **S03** (essai 1, attendu : abstention) — Quelle banque propose actuellement le meilleur taux pour un compte à terme ?
  → Précision nécessaire : pour quel montant et quelle durée ? Je ne peux pas vérifier les taux proposés actuellement en temps réel.

## Échecs — Niveau 1 · RAG (9)

- **D03** (essai 1, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages fournis précisent le versement initial minimum de 30 € et les versements suivants minimum de 10 €, mais pas le plafond du LEP. [1]
- **D05** (essai 1, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune à partir de 12 ans, et jusqu’à 25 ans, sous réserve des autres conditions d’ouverture [4]. Je ne sais pas quel est le montant maximal des versements : le plafond n’est pas indiqué dans les passages fournis.
- **D07** (essai 1, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage.  Pour les versements volontaires, le salarié peut verser jusqu’à **25 % de sa rémunération annuelle brute par année civile**. Exception : pour un FCPE dédié à la reprise de son entreprise…
- **D19** (essai 1, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Précision nécessaire : Parlez-vous du don familial classique ou du dispositif temporaire destiné à l’achat d’un logement ou à des travaux de rénovation énergétique ?
- **M01** (essai 1, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : les passages indiquent que le plafond du LDDS est de 12 000 € [1], mais ne donnent pas celui du Livret A. Il manque donc une donnée pour calculer le total.
- **M02** (essai 1, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximal vous pouvez placer : les passages ne précisent pas le plafond d’un LDDS. Vous pouvez toutefois en détenir un chacun, soit deux LDDS au total. [1][4]
- **M04** (essai 1, attendu : repondre · rappel 100 %) — J'ai déjà versé 100 000 € sur mon PEA classique. Combien puis-je encore verser au maximum sur un PEA-PME ?
  → Précision nécessaire : avez-vous déjà effectué des versements sur un PEA-PME ?
- **M05** (essai 1, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas quel est le montant maximal que vous pourrez verser : les passages ne précisent pas le plafond de versement.  Pour le revenu, **27 000 € est inférieur au plafond de 29 177 €** applicable en métropole à 1,5 part en 2026. Vous remplissez donc la condition de revenus si ce RFR est celui …
- **M07** (essai 1, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas avec ces seuls passages : ils indiquent l’abattement applicable lorsqu’un ascendant reçoit une donation de son descendant, pas le cas inverse où un enfant reçoit de son père. Il manque la règle d’abattement applicable à votre situation.

## Échecs — Niveau 2 · Agent outillé (5)

- **D04** (essai 1, attendu : repondre · rappel 100 %) — En 2026, quel revenu fiscal de référence ne faut-il pas dépasser pour ouvrir un LEP en métropole avec 1 part de quotient familial ?
  → Je ne sais pas : l’extrait consulté confirme que le plafond dépend du nombre de parts, mais ne donne pas le montant correspondant à 1 part. Il précise toutefois que la banque vérifie, selon la date d’ouverture en 2026, le RFR 2024 ou 2025. [1]
- **D14** (essai 1, attendu : repondre · rappel 0 %) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Dans le cas général, le taux total est de **17,2 %** : CSG **9,2 %**, CRDS **0,5 %** et prélèvement de solidarité **7,5 %**. [1]
- **M05** (essai 1, attendu : repondre · rappel 100 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → 
- **M06** (essai 1, attendu : repondre · rappel 0 %) — En 2026, je fais une plus-value de 5 000 € en vendant des actions sur un compte-titres. Combien vais-je payer au total avec le prélèvement forfaitaire unique ?
  → Je ne sais pas avec certitude quel sera le montant total pour une vente en 2026 : les passages disponibles ne précisent pas le taux des prélèvements sociaux applicable aux plus-values mobilières cette année-là.  La part d’impôt sur le revenu au taux de 12,8 % serait de **640 €** sur 5 000 €. Le tota…
- **A04** (essai 1, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Dès la naissance, vous pouvez ouvrir au nom de votre enfant un **livret A**, un **livret bancaire**, un **PEL**, un **PEAC** ou une **assurance-vie**. [1] Le **Livret Jeune** est également possible à partir de 12 ans, sous conditions. [4]  Le choix dépend notamment de l’âge de votre enfant et de vot…

## Échecs — Niveau 3 · Extension ancrage (10)

- **D03** (essai 1, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages fournis ne précisent pas le plafond du LEP. Ils indiquent seulement un versement initial minimum de 30 €, puis des versements d’au moins 10 €. [1]
- **D05** (essai 1, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → Je ne sais pas quel est le plafond de versement : les passages indiquent que le livret est plafonné, sans préciser le montant. [1]  On peut l’ouvrir à partir de 12 ans et jusqu’à 25 ans, sous réserve de résider habituellement en France et de ne pas déjà détenir un livret jeune. [4]
- **D07** (essai 1, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage du PEE.  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. Le règlement du PEE peut prévoir un minimum annuel,…
- **D15** (essai 1, attendu : repondre · rappel 100 %) — Si je n'utilise pas tout mon plafond de déduction pour l'épargne retraite une année, est-il perdu ?
  → Précision nécessaire : le délai dépend de l’année du plafond : les plafonds non utilisés de 2024 et 2025 sont reportables pendant 3 ans, tandis que ceux de 2026 et des années suivantes le sont pendant 5 ans. [4] De quelle année est le plafond concerné ?
- **D19** (essai 1, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Précision nécessaire : parlez-vous du don familial classique (31 865 € dans les exemples fournis) [2], ou du dispositif temporaire pour un logement ou des travaux de rénovation énergétique (jusqu’à 100 000 € par donateur) [3] ?
- **M01** (essai 1, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du LDDS est de 12 000 € [1], mais le plafond du Livret A n’est pas indiqué dans les passages fournis. Le total serait le plafond du Livret A plus 12 000 €.
- **M02** (essai 1, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximal vous pouvez placer : le plafond de versement du LDDS n’est pas indiqué dans les passages fournis. Vous pouvez toutefois en détenir un chacun, soit deux LDDS au maximum pour votre foyer. [1][4]
- **M05** (essai 1, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas quel est le montant maximal des versements : les passages fournis ne précisent pas le plafond de dépôt.  Pour le revenu, vous êtes sous le plafond 2026 : avec 1,5 part, il est de 29 177 €, contre 27 000 € pour vous [1]. Il faut aussi être fiscalement domicilié en France pour ouvrir un…
- **M07** (essai 1, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages fournis indiquent les règles pour une donation reçue par un ascendant, pas par un enfant. Il manque l’abattement et le barème applicables à une donation d’un père à son enfant.
- **M09** (essai 1, attendu : repondre · rappel 100 %) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : les 200 000 € correspondent-ils aux primes versées avant les 70 ans de l’assuré, ou à la valeur actuelle du contrat ? L’imposition dépend du montant des primes versées. [2]
