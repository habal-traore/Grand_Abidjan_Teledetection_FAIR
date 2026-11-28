# Préparation publique du 28 novembre 2026

## Changements

- Licence MIT pour le code original et CC BY 4.0 pour les textes originaux, sur choix explicite de l’auteur ; exclusions des données et tiers.
- Externalisation des six géométries dans les dix fichiers GEE qui les contenaient ; échec explicite sans données autorisées.
- Pseudonymisation des racines locales dans les rapports ; compteurs, paramètres, SHA des données et résultats conservés.
- Conservation des empreintes historiques dans les métadonnées, manifestes publics recalculés, contrôle de publication automatisé.
- Présentation du statut public et de ses limites, procédure de demande d’accès et distinction entre identité historique, correction et validation prédictive.

Les rapports sont les preuves des exécutions du 27 novembre, adaptées pour diffusion ; leurs affirmations ne constituent pas des réexécutions du code expurgé. Les noms `original` sont conservés pour les références, sans promettre une identité binaire avec les sources privées. Le journal `metadata/ADAPTATIONS_PUBLICATION.json` identifie les adaptations.

## Paramètres et correspondance scientifique

V3 utilise 0,60 pour la proximité urbaine, 0,40 pour les routes et des décroissances exponentielles de 1 500 m et 1 000 m. Les sources contrôlées et configurations figurent dans `config/scenarios.yaml` et les dossiers V3/variantes. Ces valeurs restent des choix exploratoires ; aucune calibration statistique ou analyse de sensibilité de ces poids n’est établie par les vérifications. Les distances sont des échelles de décroissance, pas des rayons maximaux. Markov B utilise 0,65/0,35 avec un voisinage 5 × 5 et n’est pas V3.

Le champ ancien `surf_ha = 3830893.737` est conservé comme attribut source non fiable, pas comme surface en hectares du territoire. Le rapport de limite donne environ 3 858,50 km² géodésiques pour le shapefile et 3 858,31 km² pour le GeoPackage. Le domaine raster commun de 3 836,21 km² correspond à un autre objet. Aucun de ces objets ne doit être substitué silencieusement à un autre.

La validation indépendante des 300 points, ses pondérations et incertitudes n’a pas été entièrement recalculée. La validation interne V5 n’en tient pas lieu. Les résultats Markov historiques et les variantes de protection restent distincts ; aucune nouvelle variante n’est adoptée comme résultat de l’article.

## Restriction historique à résoudre

Le dépôt était déjà public lors du contrôle. Les anciens commits contiennent les imports de coordonnées et les racines locales de la livraison privée. Un commit de nettoyage ne les efface pas. La copie courante est expurgée, mais l’assainissement intégral exige soit une autorisation publique explicite des ayants droit sur ces coordonnées, soit une purge coordonnée de l’historique, des branches et des références de pull requests, avec traitement des caches/copies par GitHub si nécessaire. Une réécriture distante destructive ne fait pas partie du nettoyage courant.

Les droits sur les données externes restent non acquis : elles ne sont pas redistribuées. L’absence de ces données limite la reproduction autonome mais n’empêche pas de publier honnêtement le code et les preuves accessibles. Aucun DOI, version publiée ou validation complète ne doit être inventé.
