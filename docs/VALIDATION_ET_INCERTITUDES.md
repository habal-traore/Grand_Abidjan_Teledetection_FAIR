# Validation et incertitudes

Valeurs indiquées par le manuscrit, **non recalculées depuis les points d'échantillonnage dans le dépôt** :

| Indicateur | 2020 | 2026 |
|---|---:|---:|
| Exactitude globale pondérée | 92,99 % | 93,35 % |
| Précision utilisateur de l'urbain | 69,70 % | 70,10 % |
| Précision producteur de l'urbain | 52,38 % | 58,31 % |
| Surface urbaine cartographiée | 287,33 km² | 318,80 km² |

Échantillon de référence annoncé : 300 points interprétés sur images Sentinel-2. Le gain net cartographié de 31,47 km² **ne prouve pas une croissance réelle de même ampleur**.

L'estimation ajustée appariée du gain net est d'environ +0,95 km², avec un intervalle de confiance d'environ [-0,91, 2,80] km² ; elle repose sur un seul point de référence devenu urbain et doit être recalculée et revue avant diffusion de ses fichiers de support.

## À documenter
- Strates, effectifs et probabilités de tirage.
- Dates exactes des images de référence, procédure d'interprétation, gestion des cas ambigus.
- Matrices de confusion pondérées, formules de variance et intervalles de confiance.
- Contrôles des transitions et distinction erreur de superficie / erreur de localisation.
- Limites liées à la rareté relative de la classe urbaine.

## Contrôles livrés au 27 novembre 2026

Les surfaces classées et les transitions ont été recalculées sur les
alignements vérifiés. Pour 2020–2026 : gains 115,6626 km², pertes apparentes
84,1914 km², solde net cartographique +31,4712 km². Cela ne transforme pas
ce solde en estimation indépendante de croissance réelle.

La validation interne GEE du second essai V5 donne 366/499 (73,35 %), kappa
0,6300, avec seulement 14 pixels urbains de validation. Ce contrôle interne
n’est pas la validation indépendante pondérée à 300 points annoncée dans
le manuscrit. Les valeurs de 92,99 % et 93,35 % du tableau ci-dessus ne
sont donc pas confirmées par la seule reproduction de la carte V5.

Les modèles prospectifs conservent des hypothèses exploratoires. Le
départage stable fixe une source d’ambiguïté numérique et permet une
comparaison contrôlée des protections, mais ne valide ni les prévisions
urbaines ni une probabilité statistique attachée aux deux graines testées.

