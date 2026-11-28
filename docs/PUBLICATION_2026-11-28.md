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

## Historique réécrit et références GitHub résiduelles

À la demande explicite de l’auteur, les historiques des trois branches ont été réécrits le 28 novembre 2026. Les anciennes versions privées ont été retirées de l’ascendance des branches. Les versions publiques actuelles du code et des preuves sont conservées, avec des instantanés publics distincts pour les travaux de documentation. L’historique détaillé, ses messages, auteurs et dates restent dans une sauvegarde locale qui ne doit pas être publiée. Cette méthode évite de republier les rapports intermédiaires issus des archives privées. Le manuel de la branche de documentation est conservé séparément, sans fusion automatique.

Ce nettoyage des branches ne permet pas de certifier l’effacement complet des copies déjà exposées. Les références internes des pull requests, notamment la pull request fusionnée nº 1, et les vues en cache des anciens commits peuvent conserver les données. Les références `refs/pull/` sont gérées par GitHub. Une demande au support GitHub reste nécessaire pour leur déréférencement et la purge des caches ; son traitement dépend de GitHub. Voir [historique et clones](HISTORIQUE_ET_CLONES.md).

Les droits sur les données externes restent non acquis : elles ne sont pas redistribuées. Leur absence limite la reproduction autonome mais n’empêche pas de publier honnêtement le code et les preuves accessibles. Aucun DOI ou validation scientifique complète n’est revendiqué.
