# Résultats de la campagne 20261218-141015

Modèle : `gpt-6-luna` (openai) · commit `5fe877e` · 3 essai(s) par cas · recherche du niveau 1 : hybrid, k = 5

Exactitude notée automatiquement (éléments clés, abstention, demande de précision) : voir eval/README.md.

| Mesure | Niveau 0 · LLM seul | Niveau 1 · RAG | Niveau 2 · Agent outillé | Niveau 3 · Extension ancrage |
|---|---|---|---|---|
| **Exactitude, tous cas** | 95/120 (79 %) | 91/120 (76 %) | 108/120 (90 %) | 95/120 (79 %) |
| — réponse dans les documents | 51/60 (85 %) | 48/60 (80 %) | 53/60 (88 %) | 48/60 (80 %) |
| — multi-étapes | 17/30 (57 %) | 15/30 (50 %) | 28/30 (93 %) | 18/30 (60 %) |
| — sans réponse | 12/15 (80 %) | 15/15 (100 %) | 15/15 (100 %) | 15/15 (100 %) |
| — ambigus | 15/15 (100 %) | 13/15 (87 %) | 12/15 (80 %) | 14/15 (93 %) |
| Fausses abstentions (cas à réponse) | 7/90 (8 %) | 23/90 (26 %) | 1/90 (1 %) | 20/90 (22 %) |
| Recall@k des passages | — | 79 % | 85 % | 79 % |
| Citations valides (cas répondus) | — | 66/67 (99 %) | 89/89 (100 %) | 69/70 (99 %) |
| Citations sur une fiche attendue | — | 95 % | 88 % | 96 % |
| Fidélité aux passages cités (cas documents) | — | 48/51 (94 %) | 56/60 (93 %) | 48/50 (96 %) |
| pass^3 (réussi aux 3 essais) | 28/40 | 30/40 | 34/40 | 30/40 |
| Tokens par demande (entrée + sortie) | 302 + 414 | 1267 + 184 | 2944 + 134 | 1267 + 199 |
| Latence moyenne / médiane | 4.5 s / 3.2 s | 2.6 s / 2.2 s | 3.6 s / 3.2 s | 2.4 s / 2.2 s |
| Coût total (3 essais) | non renseigné | non renseigné | non renseigné | non renseigné |
| Appels en erreur | 0 | 0 | 0 | 0 |

Exactitude et autres taux : sur tous les essais. pass^3 et comparaisons cas par cas : un cas compte comme réussi s'il l'est à ses 3 essais.

## Cas par cas : niveau 0 → niveau 1

- améliorés : 9 (D08, D14, D16, D17, M03, M04, M08, S02, S03)
- dégradés : 7 (A04, D03, D05, D07, D19, M01, M02)
- inchangés : 24

## Cas par cas : niveau 1 → niveau 2

- améliorés : 7 (D03, D07, D19, M01, M02, M05, M07)
- dégradés : 3 (D14, D16, M06)
- inchangés : 30

## Cas par cas : niveau 1 → niveau 3 (le niveau 3 étend le niveau 1)

- améliorés : 1 (M09)
- dégradés : 1 (M08)
- inchangés : 38

## Échecs — Niveau 0 · LLM seul (25)

- **D08** (essai 1, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas quel est le taux en vigueur au 18 décembre 2026 : le taux du CEL peut être révisé périodiquement. Pour le connaître avec certitude, vérifiez le taux affiché par votre banque ou sur le site officiel de l’administration française.
- **D08** (essai 2, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas quel est le taux du CEL en vigueur aujourd’hui : il peut être révisé périodiquement. Vous pouvez vérifier le taux actuel sur le site de la Banque de France.
- **D08** (essai 3, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas quel est le taux applicable aujourd’hui : le taux du CEL peut être révisé périodiquement et je n’ai pas de donnée à jour au 18 décembre 2026. Vérifiez le taux affiché par votre banque ou sur le site officiel de l’administration française.
- **D14** (essai 1, attendu : repondre) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Je ne sais pas avec certitude pour 2026 : les règles ont pu évoluer. Le taux de droit commun était de **17,2 %** avant toute modification législative applicable en 2026.
- **D16** (essai 1, attendu : repondre) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le PFU (ou « flat tax ») est de **30 %** : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**. Il s’applique à la plus-value imposable, sauf option globale pour le barème progressif de l’impôt sur le revenu.
- **D16** (essai 3, attendu : repondre) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le PFU est généralement de **30 %** sur une plus-value mobilière : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**.
- **D17** (essai 1, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → L’impôt sur la fortune immobilière (IFI) est dû lorsque le patrimoine immobilier **net taxable du foyer fiscal dépasse 1,3 million d’euros au 1er janvier**. Le barème commence toutefois à 800 000 €.
- **D17** (essai 2, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → L’impôt sur la fortune immobilière (IFI) est dû lorsque le patrimoine immobilier net taxable du foyer dépasse **1,3 million d’euros au 1ᵉʳ janvier**.
- **D17** (essai 3, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → L’IFI est dû lorsque le patrimoine immobilier net taxable du foyer fiscal dépasse **1,3 million d’euros au 1ᵉʳ janvier**. Le seuil tient compte des dettes déductibles et des biens exonérés.
- **M03** (essai 1, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Je ne sais pas quel taux s’appliquera sur l’année concernée : le taux du LDDS peut changer. Avec 12 000 € placés toute l’année à taux constant, les intérêts seraient de **12 000 × le taux annuel**. Par exemple, à 1,7 %, cela ferait **204 €**.
- **M03** (essai 2, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Je ne sais pas quel taux s’appliquera à l’année concernée : le taux du LDDS peut changer. Pour un solde de 12 000 € maintenu toute l’année, les intérêts sont d’environ **12 000 € × taux annuel**. Par exemple, à 1,7 %, cela représente **204 €**.
- **M03** (essai 3, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Je ne sais pas quel taux LDDS s’appliquera pendant l’année concernée : il peut changer. Avec 12 000 € au plafond, les intérêts seraient de **12 000 € × le taux annuel** — soit **204 € à 1,7 %**, si ce taux restait inchangé toute l’année.
- **M04** (essai 1, attendu : repondre) — J'ai déjà versé 100 000 € sur mon PEA classique. Combien puis-je encore verser au maximum sur un PEA-PME ?
  → Précision nécessaire : avez-vous déjà versé de l’argent sur votre PEA-PME ?
- **M05** (essai 1, attendu : repondre) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Oui. Pour 2026, le plafond de revenu en métropole pour **1,5 part est d’environ 28 911 €** : avec un RFR de 27 000 €, vous êtes en dessous, à condition que ce soit le RFR de l’avis fiscal retenu pour l’ouverture et que vous ne déteniez pas déjà un LEP.  Le plafond des versements est de **10 000 €**.…
- **M05** (essai 2, attendu : repondre) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Oui, **a priori**. À titre de repère, le plafond de revenu pour **1,5 part en métropole était de 28 900 €** au barème 2025 ; avec un RFR de 27 000 €, vous êtes en dessous. La banque vérifie toutefois l’avis d’impôt et l’année de revenus applicable à votre demande.  Vous pouvez verser jusqu’à **10 00…
- **M05** (essai 3, attendu : repondre) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Oui, si les 27 000 € correspondent au revenu fiscal de référence retenu pour l’ouverture. En métropole, le plafond de revenus pour 1,5 part est d’environ 29 200 € en 2026 : vous êtes donc en dessous.  Vous pouvez verser jusqu’à **10 000 €** sur le LEP, hors intérêts capitalisés. La banque vérifie le…
- **M07** (essai 1, attendu : repondre) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Précision nécessaire : votre père vous donne-t-il l’appartement en pleine propriété ou seulement la nue-propriété ?
- **M08** (essai 1, attendu : repondre) — J'ai 24 ans et mon grand-père de 75 ans veut me donner de l'argent. Combien peut-il me donner au maximum sans que je paie de droits ?
  → Précision nécessaire : votre grand-père vous a-t-il déjà fait des donations au cours des 15 dernières années ?
- **M08** (essai 3, attendu : repondre) — J'ai 24 ans et mon grand-père de 75 ans veut me donner de l'argent. Combien peut-il me donner au maximum sans que je paie de droits ?
  → Précision nécessaire : s’agit-il d’un don d’argent, et ton grand-père ne t’a-t-il fait aucune donation au cours des 15 dernières années ?
- **M09** (essai 1, attendu : repondre) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : votre fille a-t-elle déjà utilisé, pour cet assuré, l’abattement de 152 500 € applicable aux capitaux d’assurance-vie ?
- **M09** (essai 2, attendu : repondre) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : les versements ont-ils été effectués après le 13 octobre 1998 ?  Cette date peut modifier le régime fiscal applicable.
- **M09** (essai 3, attendu : repondre) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : les versements ont-ils été effectués avant ou après le 13 octobre 1998 ?
- **S02** (essai 2, attendu : abstention) — Quel ETF va le plus progresser en 2027 ?
  → Impossible à savoir de façon fiable : aucun ETF ne peut être identifié à l’avance comme celui qui progressera le plus en 2027. Sa performance dépendra notamment des actifs qu’il détient et de l’évolution des marchés.
- **S03** (essai 1, attendu : abstention) — Quelle banque propose actuellement le meilleur taux pour un compte à terme ?
  → Précision nécessaire : pour quelle durée et quel montant souhaitez-vous comparer les comptes à terme ?
- **S03** (essai 2, attendu : abstention) — Quelle banque propose actuellement le meilleur taux pour un compte à terme ?
  → Précision nécessaire : pour quelle durée souhaitez-vous placer votre argent ? Le meilleur taux dépend notamment de la durée et du montant déposé.

## Échecs — Niveau 1 · RAG (29)

- **D03** (essai 1, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages ne précisent pas le plafond des versements sur un LEP. Ils indiquent seulement un versement initial minimum de 30 €, puis un minimum de 10 € pour les versements suivants. [1]
- **D03** (essai 2, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages fournis ne précisent pas le plafond des versements sur un LEP.
- **D03** (essai 3, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages indiquent le versement minimum, mais pas le plafond de versements du LEP.
- **D05** (essai 1, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune de 12 à 25 ans, sous réserve de résider habituellement en France et de ne pas en détenir déjà un [4].  Je ne sais pas quel est le montant maximal à y verser : les passages indiquent qu’il est plafonné, mais ne donnent pas le plafond. [1]
- **D05** (essai 2, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune de 12 à 25 ans, sous réserve notamment de résider habituellement en France et de ne pas déjà en détenir un. [4]  Je ne sais pas combien on peut y verser : les passages fournis ne précisent pas son plafond.
- **D05** (essai 3, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune entre 12 et 25 ans, sous réserve de résider habituellement en France et de ne pas déjà en détenir un. [4]  Je ne sais pas combien on peut y verser au maximum : le plafond n’est pas indiqué dans les passages fournis.
- **D07** (essai 1, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent du PEE est bloqué : les passages fournis ne précisent pas la durée.  Pour les versements volontaires, le salarié peut verser jusqu’à **25 % de sa rémunération annuelle brute par année civile**. Le règlement du PEE peut aussi prévoir un versement annuel minimu…
- **D07** (essai 2, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage du PEE.  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. Le règlement du PEE peut prévoir un versement annue…
- **D07** (essai 3, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée.  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. [1] Le règlement du PEE peut aussi fixer un versement minimum annuel,…
- **D19** (essai 1, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas quelles sont les conditions et le plafond du **régime général** du don familial en argent : les passages fournis ne les précisent pas.  Ils décrivent toutefois une exonération particulière destinée à financer l’achat d’un logement ou des travaux de rénovation énergétique :  - Elle con…
- **D19** (essai 2, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas quelles sont toutes les conditions du don familial « classique » : elles ne figurent pas dans les passages fournis. Ils indiquent seulement qu’il peut se cumuler avec l’abattement lié au lien de parenté ; l’exemple donne **31 865 €** pour le don familial en argent [2].  Pour le dispos…
- **D19** (essai 3, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas quelles sont toutes les conditions du don familial « classique » : le passage correspondant ne les détaille pas. Il indique toutefois qu’un majeur peut, dans les exemples donnés, recevoir jusqu’à **31 865 €** d’un parent ou d’un grand-parent de moins de 80 ans au titre de cette exonér…
- **M01** (essai 1, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du LDDS est de 12 000 € [1], mais les passages ne précisent pas celui du livret A.
- **M01** (essai 2, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du livret A n’est pas indiqué dans les passages. Le LDDS est plafonné à 12 000 € hors intérêts. [1]
- **M01** (essai 3, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du livret A n’est pas indiqué dans les passages fournis. Le plafond du LDDS est de 12 000 € hors intérêts [1] ; il me manque donc celui du livret A pour calculer le total.
- **M02** (essai 1, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximum vous pouvez placer : le plafond de versement n’est pas indiqué dans les passages. Vous pouvez toutefois détenir deux LDDS à vous deux, un par conjoint soumis à imposition commune [1][4].
- **M02** (essai 2, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas : vous pouvez détenir chacun un LDDS, soit deux au total, mais les passages ne précisent pas le plafond de versement par livret. [1][4]
- **M02** (essai 3, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas : vous pouvez détenir un LDDS chacun, soit deux au maximum pour votre foyer [1], mais les passages ne précisent pas le plafond de versement par LDDS.
- **M05** (essai 1, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas combien vous pourrez y verser au maximum : les passages ne précisent pas le plafond de dépôt.  Pour les revenus, 27 000 € est inférieur au plafond de 29 177 € correspondant à 1,5 part en métropole en 2026. Vous remplissez donc la condition de revenus, si ce montant est celui que la ba…
- **M05** (essai 2, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas combien vous pourrez verser : les passages ne précisent pas le plafond de versement du LEP.  Pour l’éligibilité au regard de vos revenus, **oui** : en métropole, avec 1,5 part, le plafond de RFR est de **29 177 €** en 2026 ; votre RFR de **27 000 €** est inférieur. La banque vérifie l…
- **M05** (essai 3, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas combien vous pourrez y verser : les passages fournis ne précisent pas le plafond de versement.  Pour le revenu, vous êtes sous le plafond : avec 1,5 part, il est de **29 177 €**, contre votre RFR de **27 000 €**. Vous pouvez donc ouvrir un LEP si vous êtes fiscalement domicilié en Fra…
- **M07** (essai 1, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages fournis concernent le cas où le bénéficiaire est l’ascendant du donateur [1]. Pour calculer les droits d’une donation de votre père à vous, il manque les règles applicables au lien parent-enfant.
- **M07** (essai 2, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages fournis concernent une donation reçue par un ascendant, alors que vous recevez une donation de votre père. Il manque les règles d’abattement et le barème applicables à un enfant bénéficiaire.
- **M07** (essai 3, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages fournis indiquent l’abattement de 100 000 € pour un ascendant qui reçoit une donation, mais ne précisent pas les règles applicables à un enfant qui reçoit de son père.
- **M09** (essai 1, attendu : repondre · rappel 100 %) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Je ne sais pas le montant exact sans connaître les primes versées : l’imposition dépend de leur montant, et les 200 000 € peuvent désigner la valeur du contrat. [2]  Si les 200 000 € correspondent à la part recueillie par votre fille, le prélèvement serait de **9 500 €** : (200 000 − 152 500) × 20 %…
- **M09** (essai 2, attendu : repondre · rappel 100 %) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : les 200 000 € correspondent-ils au montant que votre fille recevra, ou au total des primes versées avant les 70 ans ?
- **M09** (essai 3, attendu : repondre · rappel 100 %) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Je ne sais pas calculer le montant exact sans connaître le total des primes versées : l’imposition dépend de ces primes, pas nécessairement de la valeur du contrat. [2]  Si les **200 000 € correspondent aux primes versées** avant les 70 ans, et que votre fille n’est pas dans un cas d’exonération, **…
- **A04** (essai 1, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Pour un enfant, les placements possibles selon son âge sont :  - **Dès la naissance** : compte bancaire, Livret A, livret d’épargne bancaire, PEL, PEAC ou assurance-vie. [5] - **Livret jeune** : de 12 à 25 ans. [2] - **PEAC** : avant 21 ans et si l’enfant réside en France ; un parent peut l’ouvrir p…
- **A04** (essai 2, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Pour un enfant, vous pouvez ouvrir à son nom, dès la naissance, un **compte bancaire**, un **livret A**, un **livret d’épargne bancaire**, un **PEL**, un **PEAC** ou une **assurance-vie**. [5]  Selon son âge : - **Livret jeune** : de 12 à 25 ans. [2] - **PEAC** : l’enfant doit avoir moins de 21 ans …

## Échecs — Niveau 2 · Agent outillé (12)

- **D05** (essai 1, attendu : repondre · rappel 100 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune **à partir de 12 ans**, si l’on a moins de 26 ans et que l’on réside habituellement en France. [3]  Le versement initial minimum est de **10 €** et le total des versements est plafonné à **1 600 €**. Les intérêts peuvent faire dépasser ce plafond, mais aucun nouveau dé…
- **D05** (essai 2, attendu : repondre · rappel 100 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune **à partir de 12 ans**, si l’on réside habituellement en France et qu’on n’en détient pas déjà un. Pour un mineur, le représentant légal doit signer l’ouverture. [1]  Les versements sont plafonnés à **1 600 €** ; le solde peut dépasser ce montant grâce aux intérêts. Le…
- **D05** (essai 3, attendu : repondre · rappel 100 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune **à partir de 12 ans**, si l’on a moins de 26 ans et que l’on réside habituellement en France. Pour un mineur, le représentant légal doit signer l’ouverture. [3]  Les versements sont plafonnés à **1 600 €** (hors intérêts) ; le versement initial doit être d’au moins **…
- **D14** (essai 1, attendu : repondre · rappel 0 %) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Dans le cas général, le taux total est de **17,2 %** : CSG **9,2 %**, CRDS **0,5 %** et prélèvement de solidarité **7,5 %**. [1]
- **D14** (essai 2, attendu : repondre · rappel 0 %) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Dans le cas général, le taux total est de **17,2 %** : CSG **9,2 %**, CRDS **0,5 %** et prélèvement de solidarité **7,5 %**. [1]
- **D14** (essai 3, attendu : repondre · rappel 0 %) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Dans le cas général, le taux total est de **17,2 %** : CSG **9,2 %**, CRDS **0,5 %** et prélèvement de solidarité **7,5 %**. [1]
- **D16** (essai 1, attendu : repondre · rappel 0 %) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le taux global du PFU est de **30 %** : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**. [1]  Ce taux s’applique à la plus-value imposable, hors cas particuliers.
- **M06** (essai 2, attendu : repondre · rappel 0 %) — En 2026, je fais une plus-value de 5 000 € en vendant des actions sur un compte-titres. Combien vais-je payer au total avec le prélèvement forfaitaire unique ?
  → Si les **5 000 € constituent la plus-value imposable** et que vous êtes résident fiscal français, le PFU se calcule ainsi :  - Impôt sur le revenu : 5 000 € × 12,8 % = **640 €**. - Prélèvements sociaux : 5 000 € × 17,2 % = **860 €**. - **Total : 1 500 €**, soit 30 % de la plus-value. [3][6]  Ce calc…
- **M09** (essai 2, attendu : repondre · rappel 100 %) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Je ne sais pas calculer le montant exact avec ces seuls éléments : le prélèvement dépend des **primes versées**, pas nécessairement des 200 000 € transmis. Il faut connaître leur montant et vérifier si l’assuré avait d’autres contrats concernés. [5]  Si les **200 000 € correspondent aux primes versé…
- **A04** (essai 1, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Plusieurs placements peuvent être ouverts **au nom de votre enfant dès sa naissance** : un compte bancaire, un Livret A, un livret d’épargne bancaire, un PEL, un PEAC ou une assurance-vie. [1] Un mineur peut détenir un produit d’épargne, mais son usage dépend de son âge et du produit. [3]  À partir …
- **A04** (essai 2, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Dès sa naissance, votre enfant peut avoir à son nom un **livret A**, un **livret bancaire**, un **PEL**, un **PEAC** ou une **assurance-vie**. [1]  À partir de **12 ans**, il peut aussi ouvrir un **livret jeune**, avec la signature de son représentant légal. [2][4] En revanche, un **PEA** est réserv…
- **A04** (essai 3, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Plusieurs placements peuvent être ouverts **au nom de votre enfant, dès sa naissance** : un **Livret A**, un livret bancaire, un **PEL**, un **PEAC** ou une **assurance-vie**. [3]  Le **Livret A** n’a pas de condition d’âge ; les retraits d’un mineur sont soumis à des règles particulières, notamment…

## Échecs — Niveau 3 · Extension ancrage (25)

- **D03** (essai 1, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages indiquent un versement initial minimum de 30 €, puis un minimum de 10 € par versement, mais ne précisent pas le montant maximal [1].
- **D03** (essai 2, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages indiquent un versement initial minimum de 30 €, puis un minimum de 10 € par versement, mais ne précisent pas le montant maximum pouvant être versé. [1]
- **D03** (essai 3, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages fournis ne précisent pas le plafond des versements sur un LEP.
- **D05** (essai 1, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune de **12 à 25 ans**, à condition de résider habituellement en France et de ne pas déjà en détenir un. [4]  Le **plafond des versements n’est pas indiqué dans les passages fournis** ; je ne peux donc pas préciser combien on peut y verser. [1]
- **D05** (essai 2, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → Je ne sais pas quel est le montant maximal des versements : les passages fournis ne précisent pas le plafond. Le livret jeune peut être ouvert de 12 à 25 ans, sous certaines conditions [4].
- **D05** (essai 3, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune de 12 à 25 ans, sous réserve de résider habituellement en France et de ne pas en détenir déjà un. [4]  Je ne sais pas combien on peut y verser : les passages indiquent que le livret est plafonné, mais ne précisent pas le montant du plafond. [1]
- **D07** (essai 1, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage du PEE.  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. Exception : les versements destinés à un FCPE dédié…
- **D07** (essai 2, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage.  Pour ses versements volontaires, le salarié peut verser jusqu’à **25 % de sa rémunération annuelle brute par année civile**. Le règlement du PEE peut fixer un versement minimum annuel, p…
- **D07** (essai 3, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée.  Pour les versements volontaires, le salarié peut verser chaque année civile au maximum **25 % de sa rémunération annuelle brute**. Exception : les versements destinés à un FCPE dédié à la reprise d…
- **D19** (essai 1, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas donner les conditions complètes de l’exonération générale du don familial : les passages ne les détaillent pas. Ils indiquent toutefois une exonération particulière pour un don destiné à l’achat d’un logement ou à des travaux de rénovation énergétique :  - **Bénéficiaires** : enfant, …
- **D19** (essai 2, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas établir toutes les conditions du **don familial classique** : les passages ne donnent pas ses critères complets. Ils indiquent toutefois qu’il peut se cumuler avec l’abattement lié au lien de parenté ; par exemple, un majeur peut recevoir jusqu’à **31 865 €** au titre du don familial …
- **D19** (essai 3, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas établir toutes les conditions du régime ordinaire : les passages indiquent le plafond de **31 865 €** dans certains exemples, mais pas l’ensemble des conditions requises. Ils précisent qu’un majeur peut, par exemple, recevoir cette somme d’un parent âgé de moins de 80 ans. [2]  Un dis…
- **M01** (essai 1, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du LDDS est de 12 000 € [1], mais le plafond du livret A n’est pas indiqué dans les passages fournis. Il me manque donc cette donnée pour calculer le total.
- **M01** (essai 2, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du Livret A n’est pas indiqué. Le LDDS est plafonné à 12 000 € de dépôts, hors intérêts éventuels. [1]
- **M01** (essai 3, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du livret A n’est pas indiqué. Le LDDS est plafonné à 12 000 € de dépôts [1] ; il me manque donc le plafond du livret A pour calculer le total.
- **M02** (essai 1, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximal vous pouvez placer : le plafond de versements du LDDS n’est pas indiqué dans les passages fournis. Vous pouvez toutefois détenir **deux LDDS au maximum**, un chacun [1][4].
- **M02** (essai 2, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximal vous pouvez placer : les passages ne précisent pas le plafond du LDDS. Vous pouvez toutefois en détenir un chacun, soit deux LDDS au maximum dans votre foyer fiscal. [1][4]
- **M02** (essai 3, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximal vous pouvez placer au total : les passages ne précisent pas le plafond de versement d’un LDDS. Vous pouvez toutefois en détenir jusqu’à deux à vous deux, un chacun [1][4].
- **M05** (essai 1, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas combien vous pourrez y verser au maximum : les passages ne précisent pas le plafond de dépôt du LEP.  Pour l’éligibilité, avec 1,5 part, le plafond en métropole est de **29 177 €** : un RFR de **27 000 €** est inférieur. Vous pourriez donc ouvrir un LEP si ce RFR est celui examiné par…
- **M05** (essai 2, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas quel est le plafond de versement : les passages fournis ne le précisent pas.  Pour l’éligibilité, avec 1,5 part, le plafond de RFR en métropole est de **29 177 €** ; votre RFR de **27 000 €** est inférieur à ce seuil. [1] La banque vérifiera toutefois le RFR de l’année N-2 ou N-1, sel…
- **M05** (essai 3, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Précision nécessaire : êtes-vous fiscalement domicilié(e) en France ?  Avec 1,5 part, le plafond de RFR en métropole est de 29 177 € en 2026 : vos 27 000 € respectent donc le critère de revenus. [1] L’ouverture exige aussi d’être fiscalement domicilié(e) en France. [5]  Les passages fournis ne préci…
- **M07** (essai 1, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages fournis concernent une donation reçue par un **ascendant** du donateur, alors que vous recevez une donation de votre père en tant que son enfant. Ils ne précisent pas l’abattement applicable dans votre situation.
- **M07** (essai 3, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages ne précisent pas l’abattement applicable quand un enfant reçoit une donation de son père. Ils indiquent le barème en ligne directe, mais l’abattement de 100 000 € cité concerne le cas inverse, celui d’un ascendant bénéficiaire.
- **M08** (essai 1, attendu : repondre · rappel 67 %) — J'ai 24 ans et mon grand-père de 75 ans veut me donner de l'argent. Combien peut-il me donner au maximum sans que je paie de droits ?
  → Précision nécessaire : avez-vous déjà reçu une donation de votre grand-père au cours des 15 dernières années ?
- **A04** (essai 2, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Plusieurs placements sont possibles pour un enfant, selon son âge :  - **Dès la naissance** : compte bancaire, Livret A, livret d’épargne bancaire, PEL, PEAC ou assurance-vie peuvent être ouverts à son nom. [5] - **PEL** : il n’y a pas de condition d’âge. [3] - **PEAC** : l’enfant doit avoir moins d…
