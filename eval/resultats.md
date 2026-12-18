# Résultats de la campagne 20261218-144455

Modèle : `gpt-6-luna` (openai) · commit `7faa4fa` · 3 essai(s) par cas · recherche du niveau 1 : hybrid, k = 5

Exactitude notée automatiquement (éléments clés, abstention, demande de précision) : voir eval/README.md.

| Mesure | Niveau 0 · LLM seul | Niveau 1 · RAG | Niveau 2 · Agent outillé | Niveau 3 · RAG correctif |
|---|---|---|---|---|
| **Exactitude, tous cas** | 95/120 (79 %) | 93/120 (78 %) | 106/120 (88 %) | 114/120 (95 %) |
| — réponse dans les documents | 49/60 (82 %) | 48/60 (80 %) | 50/60 (83 %) | 56/60 (93 %) |
| — multi-étapes | 18/30 (60 %) | 15/30 (50 %) | 29/30 (97 %) | 28/30 (93 %) |
| — sans réponse | 13/15 (87 %) | 15/15 (100 %) | 15/15 (100 %) | 15/15 (100 %) |
| — ambigus | 15/15 (100 %) | 15/15 (100 %) | 12/15 (80 %) | 15/15 (100 %) |
| Fausses abstentions (cas à réponse) | 9/90 (10 %) | 21/90 (23 %) | 1/90 (1 %) | 2/90 (2 %) |
| Recall@k des passages | — | 79 % | 86 % | 91 % |
| Citations valides (cas répondus) | — | 69/69 (100 %) | 89/89 (100 %) | 86/88 (98 %) |
| Citations sur une fiche attendue | — | 96 % | 85 % | 94 % |
| Fidélité aux passages cités (cas documents) | — | 49/51 (96 %) | 55/60 (92 %) | 56/58 (97 %) |
| pass^3 (réussi aux 3 essais) | 29/40 | 29/40 | 34/40 | 36/40 |
| Tokens par demande (entrée + sortie) | 302 + 400 | 1267 + 187 | 2930 + 129 | 2111 + 296 |
| Latence moyenne / médiane | 3.9 s / 2.6 s | 2.6 s / 2.3 s | 3.3 s / 2.8 s | 3.2 s / 2.0 s |
| Coût total (3 essais) | non renseigné | non renseigné | non renseigné | non renseigné |
| Appels en erreur | 0 | 0 | 0 | 0 |

Exactitude et autres taux : sur tous les essais. pass^3 et comparaisons cas par cas : un cas compte comme réussi s'il l'est à ses 3 essais.

## Cas par cas : niveau 0 → niveau 1

- améliorés : 8 (D04, D08, D16, D17, M03, M06, M10, S03)
- dégradés : 8 (D03, D05, D07, D19, M01, M02, M04, M08)
- inchangés : 24

## Cas par cas : niveau 1 → niveau 2

- améliorés : 10 (D03, D07, D19, M01, M02, M04, M05, M07, M08, M09)
- dégradés : 5 (A04, D14, D16, D17, M06)
- inchangés : 25

## Cas par cas : niveau 1 → niveau 3 (le niveau 3 étend le niveau 1)

- améliorés : 7 (D03, D19, M01, M02, M04, M05, M08)
- dégradés : 0 (—)
- inchangés : 33

## Échecs — Niveau 0 · LLM seul (25)

- **D04** (essai 1, attendu : repondre) — En 2026, quel revenu fiscal de référence ne faut-il pas dépasser pour ouvrir un LEP en métropole avec 1 part de quotient familial ?
  → Je ne sais pas : je ne peux pas confirmer le plafond officiel applicable en 2026 pour une part en métropole. Il faut vérifier le plafond de ressources LEP publié pour cette année.
- **D04** (essai 2, attendu : repondre) — En 2026, quel revenu fiscal de référence ne faut-il pas dépasser pour ouvrir un LEP en métropole avec 1 part de quotient familial ?
  → Je ne sais pas avec certitude : il me manque le plafond officiel du LEP applicable en 2026, qui est revalorisé chaque année.
- **D08** (essai 1, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas quel taux s’applique au 18 décembre 2026 : le taux du CEL peut être révisé et je ne dispose pas d’une donnée à jour.
- **D08** (essai 2, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas quel est le taux en vigueur aujourd’hui : le taux du CEL peut être révisé. Vérifiez le taux applicable à la période qui vous intéresse auprès de votre banque ou sur un site officiel.
- **D08** (essai 3, attendu : repondre) — Quel est le taux d'intérêt d'un compte épargne logement ?
  → Je ne sais pas quel est le taux en vigueur au 18 décembre 2026. Le dernier taux que je peux confirmer est de **1,25 % brut par an**, en vigueur depuis le 1ᵉʳ février 2025 ; le taux du CEL peut être révisé.
- **D16** (essai 1, attendu : repondre) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le PFU est en principe de **30 %** : **12,8 %** d’impôt sur le revenu et **17,2 %** de prélèvements sociaux. Vous pouvez toutefois opter pour le barème progressif de l’impôt sur le revenu.
- **D16** (essai 2, attendu : repondre) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le taux global du prélèvement forfaitaire unique est de **30 %** : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**.
- **D16** (essai 3, attendu : repondre) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le PFU est en principe de **30 %** sur la plus-value : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**.
- **D17** (essai 1, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → L’IFI est dû si le patrimoine immobilier **net taxable du foyer fiscal dépasse 1,3 million d’euros au 1ᵉʳ janvier**. Une fois ce seuil franchi, le barème s’applique à partir de **800 000 €**.
- **D17** (essai 2, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → L’impôt sur la fortune immobilière (IFI) concerne les foyers dont le patrimoine immobilier net taxable dépasse **1,3 million d’euros au 1er janvier**. Il se calcule toutefois à partir de **800 000 €** une fois le seuil de 1,3 million atteint.
- **D17** (essai 3, attendu : repondre) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → L’impôt sur la fortune immobilière (IFI) concerne les foyers dont le patrimoine immobilier **net taxable dépasse 1,3 million d’euros au 1ᵉʳ janvier**. Ce seuil s’apprécie après déduction des dettes admises par la loi.
- **M03** (essai 1, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Je ne sais pas quel taux du LDDS s’applique à la période que vous visez : il peut changer. Avec **12 000 €** au plafond pendant toute l’année, les intérêts sont **12 000 € × le taux annuel**. Par exemple, à **1,7 %**, cela ferait **204 €** sur un an.
- **M03** (essai 2, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Je ne sais pas quel taux s’applique pendant l’année concernée. Avec 12 000 € au plafond pendant un an, les intérêts sont de **12 000 € × le taux annuel** — par exemple, **204 € à 1,7 %**.
- **M03** (essai 3, attendu : repondre) — Combien d'intérêts rapporte en un an un LDDS rempli au plafond toute l'année ?
  → Je ne sais pas quel taux s’applique à la période que vous visez. Avec 12 000 € maintenus au plafond toute l’année et un taux constant de **x %**, le LDDS rapporte **120 × x euros**. Par exemple, à 1,7 %, cela ferait **204 €**, nets d’impôts et de prélèvements sociaux.
- **M05** (essai 1, attendu : repondre) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Oui, a priori. Avec 1,5 part, le plafond de revenu fiscal de référence en métropole était de **28 919 €** selon le barème 2025 : avec 27 000 €, vous êtes en dessous. La banque vérifiera toutefois le RFR de l’année fiscale applicable à votre demande.  Vous pourrez verser jusqu’à **10 000 €** sur le L…
- **M05** (essai 3, attendu : repondre) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Oui, **a priori** : pour 1,5 part, le plafond métropolitain était de **28 919 € de RFR en 2025**. Avec 27 000 €, vous êtes en dessous. Vérifiez toutefois que le RFR indiqué est celui de l’avis fiscal retenu par la banque pour votre demande.  Le plafond de versements du LEP est de **10 000 €**, hors …
- **M06** (essai 2, attendu : repondre) — En 2026, je fais une plus-value de 5 000 € en vendant des actions sur un compte-titres. Combien vais-je payer au total avec le prélèvement forfaitaire unique ?
  → Je ne sais pas si le taux du PFU applicable en 2026 a été modifié. Au taux de référence de **30 %** — 12,8 % d’impôt sur le revenu et 17,2 % de prélèvements sociaux — **5 000 € de plus-value entraîneraient 1 500 € de prélèvements**, soit 3 500 € nets, si ce taux s’applique.
- **M07** (essai 1, attendu : repondre) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Précision nécessaire : la donation porte-t-elle sur la pleine propriété de l’appartement, et non sur sa nue-propriété ?
- **M07** (essai 2, attendu : repondre) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Précision nécessaire : votre père vous donne-t-il la pleine propriété, ou conserve-t-il l’usufruit de l’appartement ?
- **M07** (essai 3, attendu : repondre) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Précision nécessaire : votre père vous donne-t-il l’appartement en pleine propriété ou seulement la nue-propriété ?
- **M09** (essai 1, attendu : repondre) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : le contrat a-t-il été souscrit après le 20 novembre 1991 et les versements effectués après le 13 octobre 1998 ? Ces dates déterminent le régime fiscal applicable.
- **M09** (essai 2, attendu : repondre) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : les primes ont-elles été versées après le 13 octobre 1998, et votre fille n’a-t-elle pas déjà utilisé l’abattement de 152 500 € sur d’autres contrats ?
- **M10** (essai 1, attendu : repondre) — Au 1er janvier 2026, mon patrimoine immobilier net taxable vaut 1 500 000 €. Combien d'IFI vais-je payer ?
  → Précision nécessaire : voulez-vous le montant brut avant réductions et plafonnement, ou le montant réellement dû après ces ajustements ?
- **S03** (essai 1, attendu : abstention) — Quelle banque propose actuellement le meilleur taux pour un compte à terme ?
  → Précision nécessaire : pour quelle durée et quel montant souhaitez-vous ouvrir le compte à terme ?
- **S03** (essai 3, attendu : abstention) — Quelle banque propose actuellement le meilleur taux pour un compte à terme ?
  → Précision nécessaire : quelle durée de placement et quel montant souhaitez-vous comparer ?

## Échecs — Niveau 1 · RAG (27)

- **D03** (essai 1, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages indiquent le versement minimum (30 € à l’ouverture, puis 10 €), mais pas le plafond des versements. [1]
- **D03** (essai 2, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages fournis indiquent les montants minimums de versement, mais pas le plafond des dépôts sur un LEP.
- **D03** (essai 3, attendu : repondre · rappel 0 %) — Jusqu'à quel montant peut-on verser de l'argent sur un livret d'épargne populaire ?
  → Je ne sais pas : les passages ne précisent pas le plafond des versements sur un LEP. Ils indiquent seulement un versement initial minimum de 30 €, puis des versements d’au moins 10 € [1].
- **D05** (essai 1, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → Je ne sais pas quel est le montant maximum à verser : les passages ne précisent pas le plafond. Le livret jeune peut être ouvert de 12 à 25 ans, sous réserve des autres conditions d’ouverture. [4]
- **D05** (essai 2, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune entre 12 et 25 ans, sous réserve de résider habituellement en France et de ne pas en détenir déjà un [4].  Je ne sais pas combien on peut y verser au maximum : le plafond n’est pas indiqué dans les passages fournis.
- **D05** (essai 3, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune **à partir de 12 ans**, si l’on a entre 12 et 25 ans, réside habituellement en France et n’en détient pas déjà un. Pour un mineur, la signature du représentant légal est nécessaire. [4]  Le **plafond des versements n’est pas indiqué** dans les passages fournis ; je ne …
- **D07** (essai 1, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage du PEE.  Pour les **versements volontaires**, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. Le règlement du PEE peut prévoir un versement a…
- **D07** (essai 2, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage du PEE.  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. Si les versements alimentent un FCPE spécialement d…
- **D07** (essai 3, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée de blocage du PEE.  Pour les **versements volontaires**, le salarié peut verser chaque année civile jusqu’à **25 % de sa rémunération annuelle brute**. Le règlement du PEE peut prévoir un versement a…
- **D19** (essai 1, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas quelles sont **toutes** les conditions du régime ordinaire : les passages fournis ne les détaillent pas.  - **Régime ordinaire :** les exemples indiquent une exonération de **31 865 €**, cumulable avec l’abattement lié au lien de parenté. Ils concernent un bénéficiaire majeur et un pa…
- **D19** (essai 2, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Je ne sais pas donner toutes les conditions du régime général : le passage qui les détaille n’est pas fourni. Voici ce qui est établi :  - **Don familial de somme d’argent (régime général)** : il peut être cumulé avec l’abattement lié au lien de parenté. L’exemple fourni mentionne **31 865 €** de do…
- **D19** (essai 3, attendu : repondre · rappel 0 %) — À quelles conditions un don familial de somme d'argent est-il exonéré de droits, et jusqu'à quel montant ?
  → Précision nécessaire : parlez-vous du don familial classique (plafond de 31 865 €) ou du dispositif temporaire destiné à l’achat d’un logement ou à des travaux de rénovation énergétique (jusqu’à 100 000 € par donateur) ? [2][3]
- **M01** (essai 1, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du livret A n’est pas indiqué. Le LDDS peut contenir jusqu’à 12 000 € de dépôts, hors intérêts ajoutés.[1]
- **M01** (essai 2, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : le plafond du LDDS est de 12 000 € [1], mais les passages ne précisent pas celui du livret A. Le total correspond au plafond du livret A + 12 000 €.
- **M01** (essai 3, attendu : repondre · rappel 50 %) — Si je remplis au maximum un livret A et un LDDS, combien d'argent aurai-je placé au total ?
  → Je ne sais pas : les passages indiquent le plafond du LDDS (12 000 €) [1], mais pas celui du livret A. Le total serait le plafond du livret A + 12 000 €.
- **M02** (essai 1, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximal en euros vous pouvez placer : les passages ne précisent pas le plafond d’un LDDS. Vous pouvez toutefois en détenir un chacun, soit deux LDDS au maximum dans votre foyer fiscal [1].
- **M02** (essai 2, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas quel montant maximal vous pouvez placer : le plafond de versement du LDDS n’est pas indiqué dans les passages fournis. Vous pouvez toutefois détenir chacun un LDDS, soit deux au maximum pour votre foyer fiscal [1][4].
- **M02** (essai 3, attendu : repondre · rappel 50 %) — Mon conjoint et moi sommes mariés et imposés ensemble : combien pouvons-nous placer au maximum, à nous deux, sur des LDDS ?
  → Je ne sais pas : les passages ne précisent pas le plafond de dépôt d’un LDDS. En revanche, puisque vous êtes mariés et imposés ensemble, vous pouvez détenir un LDDS chacun, soit deux au total. [1]
- **M04** (essai 3, attendu : repondre · rappel 100 %) — J'ai déjà versé 100 000 € sur mon PEA classique. Combien puis-je encore verser au maximum sur un PEA-PME ?
  → Précision nécessaire : avez-vous déjà effectué des versements sur un PEA-PME ? Si non, vous pouvez encore y verser **125 000 € maximum** : les versements cumulés sur les deux plans sont plafonnés à 225 000 €, dont 100 000 € déjà versés sur votre PEA classique. [3][4]
- **M05** (essai 1, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas combien vous pourrez y verser : les passages ne précisent pas le plafond de versement.  Pour l’éligibilité, votre RFR de 27 000 € est inférieur au plafond de 29 177 € correspondant à 1,5 part en métropole : la condition de revenus est remplie. [1] Il faut aussi être fiscalement domici…
- **M05** (essai 2, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas quel est le montant maximal que vous pourrez y verser : les passages fournis ne précisent pas le plafond de versement.  Pour le revenu, vous êtes sous le plafond applicable à 1,5 part en métropole : 27 000 € contre 29 177 €. Vous remplissez donc cette condition de revenus pour ouvrir …
- **M05** (essai 3, attendu : repondre · rappel 50 %) — J'habite en métropole, j'ai 1,5 part et un revenu fiscal de référence de 27 000 €. Puis-je ouvrir un LEP, et combien pourrai-je y verser ?
  → Je ne sais pas combien vous pourrez verser : les passages ne précisent pas le plafond de versement du LEP.  Pour le critère de revenus, votre RFR de 27 000 € est inférieur au plafond de 29 177 € pour 1,5 part en métropole en 2026. [1] La banque vérifiera le RFR de 2024 ou de 2025 selon la date de vo…
- **M07** (essai 1, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages fournis concernent une donation reçue par un ascendant, alors que vous recevez une donation de votre père. Ils ne précisent pas l’abattement ni le barème applicables à un enfant qui reçoit de son parent ; je ne peux donc pas calculer les droits avec certitude.
- **M07** (essai 2, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas calculer le montant avec les passages fournis : ils indiquent les règles quand le bénéficiaire est un ascendant du donateur, pas quand un enfant reçoit de son père [1][3][4]. Les droits dépendent du lien de parenté [2], mais le barème applicable ici n’est pas fourni.
- **M07** (essai 3, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Je ne sais pas : les passages fournis décrivent les donations reçues par un ascendant, pas celles faites par un père à son enfant. Il manque l’abattement et le barème applicables à votre situation pour calculer les droits.
- **M08** (essai 2, attendu : repondre · rappel 67 %) — J'ai 24 ans et mon grand-père de 75 ans veut me donner de l'argent. Combien peut-il me donner au maximum sans que je paie de droits ?
  → Précision nécessaire : Avez-vous déjà reçu de votre grand-père des dons au cours des 15 dernières années ? [2][3]
- **M09** (essai 3, attendu : repondre · rappel 100 %) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : quel est le montant des primes versées avant les 70 ans, hors éventuels gains ? Le régime dépend du montant des primes [2].

## Échecs — Niveau 2 · Agent outillé (14)

- **D05** (essai 1, attendu : repondre · rappel 100 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune **à partir de 12 ans**, si l’on a moins de 26 ans, réside habituellement en France et n’en possède pas déjà un. [3]  Le versement initial doit être d’au moins **10 €**. Le total des versements est plafonné à **1 600 €** ; les intérêts peuvent ensuite faire dépasser ce …
- **D05** (essai 2, attendu : repondre · rappel 100 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune **à partir de 12 ans**, si l’on a moins de 26 ans et réside habituellement en France. Pour un mineur, la signature du représentant légal est nécessaire. [3]  Le versement initial minimum est de **10 €** et le total des versements est plafonné à **1 600 €**. Les intérêt…
- **D05** (essai 3, attendu : repondre · rappel 100 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune **à partir de 12 ans**, si l’on réside habituellement en France et qu’on n’en possède pas déjà un. Pour un mineur, la signature du représentant légal est nécessaire. [3]  Le plafond des versements est de **1 600 €**. Le versement initial doit être d’au moins **10 €**. …
- **D14** (essai 1, attendu : repondre · rappel 0 %) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Dans le cas général, le taux total est de **17,2 %** : CSG **9,2 %**, CRDS **0,5 %** et prélèvement de solidarité **7,5 %**. [1]
- **D14** (essai 2, attendu : repondre · rappel 0 %) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Dans le cas général, le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026 est de **17,2 %** : CSG 9,2 %, CRDS 0,5 % et prélèvement de solidarité 7,5 %. [1]
- **D14** (essai 3, attendu : repondre · rappel 0 %) — Quel est le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026, dans le cas général ?
  → Dans le cas général, le taux total des prélèvements sociaux sur les revenus de placements perçus en 2026 est de **17,2 %** : CSG 9,2 %, CRDS 0,5 % et prélèvement de solidarité 7,5 %. Des règles particulières peuvent toutefois s’appliquer à certains placements ou situations. [1]
- **D16** (essai 1, attendu : repondre · rappel 0 %) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le taux global du PFU est **30 %** sur la plus-value imposable : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**. [1][6]
- **D16** (essai 3, attendu : repondre · rappel 0 %) — À quel taux global est imposée une plus-value sur la vente d'actions avec le prélèvement forfaitaire unique ?
  → Le taux global est de **30 %** sur la plus-value imposable : **12,8 % d’impôt sur le revenu** et **17,2 % de prélèvements sociaux**. [1]
- **D17** (essai 2, attendu : repondre · rappel 100 %) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → On est soumis à l’IFI lorsque la **valeur nette taxable du patrimoine immobilier non professionnel dépasse 1,3 million d’euros**, au 1ᵉʳ janvier 2026. [1]
- **D17** (essai 3, attendu : repondre · rappel 100 %) — À partir de quelle valeur de patrimoine immobilier doit-on payer l'impôt sur la fortune immobilière ?
  → Vous êtes soumis à l’IFI si la **valeur nette taxable de votre patrimoine immobilier non professionnel dépasse 1,3 million d’euros au 1ᵉʳ janvier**. [3]   Le calcul tient compte de certains biens exonérés et de dettes déductibles. [2]
- **M06** (essai 2, attendu : repondre · rappel 0 %) — En 2026, je fais une plus-value de 5 000 € en vendant des actions sur un compte-titres. Combien vais-je payer au total avec le prélèvement forfaitaire unique ?
  → Je ne sais pas si le taux total du PFU applicable aux plus-values de cession en 2026 est bien de 30 % : les informations disponibles confirment la part d’impôt sur le revenu de 12,8 %, mais ne précisent pas le taux des prélèvements sociaux applicable en 2026. [4]  À titre de calcul, **si le taux tot…
- **A04** (essai 1, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Dès la naissance, vous pouvez ouvrir au nom de votre enfant un **livret A**, un livret bancaire, un **PEL**, un **PEAC** ou une **assurance-vie**, sans son accord. [2]  Le **livret A** est exonéré d’impôt sur le revenu et de prélèvements sociaux. [3] Le choix dépend notamment de l’objectif et de la …
- **A04** (essai 2, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Dès la naissance, vous pouvez ouvrir au nom de votre enfant un **compte bancaire**, un **livret A**, un **livret d’épargne bancaire**, un **PEL**, un **PEAC** ou une **assurance-vie**, sans son accord. [1] Un mineur peut aussi détenir un livret ou certains produits d’épargne, mais leur utilisation d…
- **A04** (essai 3, attendu : precision) — Je veux ouvrir un placement pour mon enfant, lequel est possible ?
  → Plusieurs placements peuvent être ouverts **au nom de votre enfant dès sa naissance** : un **compte bancaire**, un **Livret A**, un livret bancaire, un **PEL**, un **PEAC** ou une **assurance-vie**. [2]  À partir de **12 ans**, il peut aussi avoir un **Livret Jeune**, avec la signature de son représ…

## Échecs — Niveau 3 · RAG correctif (6)

- **D05** (essai 1, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune entre 12 et 25 ans, sous réserve de résider habituellement en France et de ne pas en détenir déjà un [4].  Je ne sais pas quel est le montant maximal des versements : les passages indiquent que le livret est plafonné, sans préciser le plafond [1].
- **D05** (essai 3, attendu : repondre · rappel 50 %) — À quel âge peut-on ouvrir un livret jeune et combien peut-on y verser ?
  → On peut ouvrir un livret jeune à partir de 12 ans, à condition d’avoir entre 12 et 25 ans, de résider habituellement en France et de ne pas déjà en détenir un [4].  Je ne sais pas quel est le montant maximum que l’on peut y verser : le plafond n’est pas indiqué dans les passages fournis.
- **D07** (essai 1, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages indiquent seulement qu’il est indisponible pendant une certaine durée, sans préciser cette durée. [7]  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. [1…
- **D07** (essai 2, attendu : repondre · rappel 50 %) — Combien de temps l'argent d'un plan d'épargne entreprise est-il bloqué, et combien un salarié peut-il y verser chaque année ?
  → Je ne sais pas combien de temps l’argent est bloqué : les passages fournis ne précisent pas la durée d’indisponibilité du PEE.  Pour les versements volontaires, le salarié peut verser au maximum **25 % de sa rémunération annuelle brute par année civile**. [1] Le règlement du PEE peut aussi prévoir u…
- **M07** (essai 3, attendu : repondre · rappel 100 %) — Mon père me donne un appartement d'une valeur de 150 000 € et je n'ai jamais reçu d'autre donation de sa part. Combien de droits de donation vais-je payer ?
  → Précision nécessaire : êtes-vous en situation de handicap ouvrant droit à l’abattement spécifique de 159 325 € ?
- **M09** (essai 3, attendu : repondre · rappel 100 %) — Ma fille est la seule bénéficiaire d'une assurance vie de 200 000 €, alimentée avant les 70 ans de l'assuré. Combien devra-t-elle payer au décès de l'assuré ?
  → Précision nécessaire : les 200 000 € correspondent-ils aux primes versées avant les 70 ans de l’assuré, ou au capital transmis au décès ?
