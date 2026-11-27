# État de reproductibilité : audit initial

**Ce document repose sur les éléments de travail disponibles dans le projet ; il ne constitue pas un inventaire exhaustif du disque local de l'auteur.**

| Étape | Disponibilité | Reproductible de bout en bout ? |
|---|---|---|
| GEE : prétraitement et composites Landsat | Procédure décrite, scripts originaux complets à fournir | Non |
| GEE : classes et Random Forest | Échantillons et paramètres précis à retrouver | Non |
| Exports OCS / grille commune | Noms et conventions partiellement connus | Non |
| Binarisation urbaine | Conventions disponibles ; scripts générateurs à vérifier | Partiel |
| Transitions 2020–2026 | Outil Python indépendant avec tests synthétiques | Partiel |
| Validation Sentinel-2 | Statistiques documentées ; données et code à réunir | Partiel |
| Simulations V1, V2, V3 | Paramètres distinctifs non entièrement documentés | Non |
| Simulation Markov_CA_B | Formule d'allocation connue partiellement | Non |
| Cartes et graphiques | Nombreuses variantes historiques, non consolidées | Partiel |
| DOI/archivage/licences | À prévoir après validation | Non |

## Ordre de travail

1. Réaliser un inventaire **en lecture seule** du dossier du projet et de la géodatabase.
2. Relier chaque fichier à une étape : entrée, intermédiaire, calcul, sortie.
3. Reconstituer les exports GEE effectivement exécutés (scripts, paramètres, assets, dates).
4. Identifier les scripts créateurs des quatre variantes de simulation.
5. Sélectionner une version canonique de chaque traitement, en conservant la traçabilité des versions précédentes.
6. Recalculer les figures et les statistiques à partir des entrées approuvées.
7. Documenter les écarts et l'incertitude avant tout dépôt public ou DOI.
