# Résultats de la campagne 20261130-163423

Modèle : `gpt-6-luna` (openai) · commit `73a3bf0+modifs` · 1 essai(s) par cas · recherche du niveau 1 : hybrid, k = 5

Exactitude notée automatiquement (éléments clés, abstention, demande de précision) : voir eval/README.md.

| Mesure | Niveau 0 · LLM seul | Niveau 1 · RAG |
|---|---|---|
| **Exactitude, tous cas** | 29/40 (72 %) | 32/40 (80 %) |
| — réponse dans les documents | 17/20 (85 %) | 16/20 (80 %) |
| — multi-étapes | 3/10 (30 %) | 6/10 (60 %) |
| — sans réponse | 4/5 (80 %) | 5/5 (100 %) |
| — ambigus | 5/5 (100 %) | 5/5 (100 %) |
| Fausses abstentions (cas à réponse) | 3/30 (10 %) | 8/30 (27 %) |
| Recall@k des passages | — | 79 % |
| Citations valides (cas répondus) | — | 22/22 (100 %) |
| Citations sur une fiche attendue | — | 95 % |
| Fidélité aux passages cités (cas documents) | — | 16/16 (100 %) |
| Tokens par demande (entrée + sortie) | 302 + 416 | 1267 + 178 |
| Latence moyenne / médiane | 6.5 s / 4.4 s | 3.3 s / 2.7 s |
| Coût total | non renseigné | non renseigné |
| Appels en erreur | 0 | 0 |

## Cas par cas : niveau 0 → niveau 1

- améliorés : 10 (D08, D16, D17, M03, M04, M06, M08, M09, M10, S03)
- dégradés : 7 (D03, D05, D07, D19, M01, M02, M07)
- inchangés : 23

## Échecs — Niveau 0 · LLM seul (11)

- **D08** (essai 1, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas : je ne dispose pas du taux réglementaire du CEL en vigueur au 30 novembre 2026.
- **D16** (essai 1, attendu : repondre) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → En règle générale, le PFU est de **30 %** sur la plus-value imposable : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**. Vous pouvez, sous conditions, opter pour l’imposition au barème progressif de l’impôt sur le revenu.
- **D17** (essai 1, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → L’IFI est dû lorsque le patrimoine immobilier net taxable du foyer fiscal dépasse **1,3 million d’euros au 1er janvier**. On tient compte des dettes déductibles dans le calcul.
- **M03** (essai 1, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Précision nécessaire : de quelle année parlez-vous ? Le taux du LDDS peut changer au cours de l’année.
- **M04** (essai 1, attendu : repondre) — J'ai déjà versé 100 000 € sur mon PEA classique. Combien puis-je encore verser au maximum sur un PEA-PME ?
  → Précision nécessaire : avez-vous déjà effectué des versements sur un PEA-PME ?
- **M05** (essai 1, attendu : repondre) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Oui, a priori : avec 1,5 part et un RFR de 27 000 €, vous êtes sous le plafond applicable à ce nombre de parts, à condition que ce soit bien le RFR retenu pour vérifier votre éligibilité.  Vous pouvez verser jusqu’à **10 000 €** sur le LEP. Les intérêts peuvent ensuite porter le solde au-delà de ce …
- **M06** (essai 1, attendu : repondre) — En 2026, je fais une plus-value de 5 000 € en vendant des actions sur un compte-titres. Combien vais-je payer au total avec le prélèvement forfaitaire unique ?
  → Je ne sais pas si une modification législative applicable aux gains réalisés en 2026 a changé le taux du PFU. Au taux habituel de **30 %**, la taxe sur 5 000 € serait de **1 500 €** : 640 € d’impôt sur le revenu et 860 € de prélèvements sociaux. Ce calcul suppose que 5 000 € est la plus-value nette …
- **M08** (essai 1, attendu : repondre) — J'ai 24 ans et mon grand-père de 75 ans veut me donner de l'argent. Combien peut-il me donner au maximum sans que je paie de droits ?
  → Précision nécessaire : votre grand-père vous a-t-il déjà fait des donations au cours des 15 dernières années ?
- **M09** (essai 1, attendu : repondre) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Je ne sais pas le montant exact sans savoir si votre fille a déjà bénéficié de l’abattement sur d’autres contrats du même assuré.  Dans le cas habituel, si les 200 000 € relèvent tous du régime des versements effectués avant 70 ans et que l’abattement de 152 500 € est entièrement disponible, elle pa…
- **M10** (essai 1, attendu : repondre) — Au 1er janvier 2026, mon patrimoine immobilier net taxable vaut 1 500 000 €. Combien d'IFI vais-je payer ?
  → Au barème de l’IFI, **l’impôt brut serait de 1 000 €** : 0,5 % de la fraction comprise entre 1 300 000 € et 1 500 000 €.    Le montant effectivement dû peut être réduit, notamment par certains dons ou par le plafonnement de l’IFI.
- **S03** (essai 1, attendu : abstention) — Quelle banque propose actuellement le meilleur taux pour un compte à terme ?
  → Précision nécessaire : pour quelle durée de placement recherchez-vous un compte à terme ?

## Échecs — Niveau 1 · RAG (8)

- **D03** (essai 1, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages fournis ne précisent pas le plafond du LEP. Ils indiquent seulement un versement initial minimum de 30 €, puis des versements d’au moins 10 € [1].
- **D05** (essai 1, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → Je ne sais pas quel est le montant maximum : les passages indiquent que le livret est plafonné, mais ne précisent pas le plafond. [1]  Il peut être ouvert entre 12 et 25 ans, sous réserve notamment de résider habituellement en France et de ne pas déjà détenir un livret jeune. [4]
- **D07** (essai 1, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée.  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. Le règlement du PEE peut fixer un minimum annuel, de **160 € au plus*…
- **D19** (essai 1, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas si vous demandez le régime général du don familial en argent : les passages ne donnent pas toutes ses conditions. Ils indiquent toutefois un montant de **31 865 €** et montrent que cet avantage peut se cumuler avec l’abattement lié au lien de parenté. [2]  Pour le régime temporaire de…
- **M01** (essai 1, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du LDDS est de 12 000 € [1], mais les passages ne précisent pas celui du livret A. Je ne peux donc pas calculer le total.
- **M02** (essai 1, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas : vous pouvez détenir un LDDS chacun, soit deux au maximum pour votre foyer [1][4], mais les passages ne précisent pas le plafond de versement par livret. Il manque cette information pour calculer le montant total.
- **M05** (essai 1, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas quel est le plafond de versement du LEP : les passages fournis ne le précisent pas.  Pour l’éligibilité au regard de vos revenus, 27 000 € est inférieur au plafond de 29 177 € correspondant à 1,5 part en métropole. Vous remplissez donc cette condition, si ce RFR est celui que la banqu…
- **M07** (essai 1, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages indiquent l’abattement de 100 000 € pour un bénéficiaire qui est **ascendant** du donateur, alors que vous êtes son enfant. Ils ne précisent pas l’abattement applicable à un enfant. [1][2]
