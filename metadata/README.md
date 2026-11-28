# Métadonnées du dépôt public

**Mise à jour : 28 novembre 2026.** Ces fichiers décrivent la copie publique et ses dépendances externes. Les preuves des exécutions du 27 novembre sont conservées dans le dossier de reproductibilité, avec les adaptations publiques et leurs empreintes documentées.

- [FAIR_STATUS.json](FAIR_STATUS.json) : état FAIR documentaire, périmètre et actions restantes ; aucune certification.
- [DEPENDANCES_ET_ACCES.json](DEPENDANCES_ET_ACCES.json) : ressources externes, empreintes, restrictions et procédure de demande.
- [ENVIRONNEMENTS_VERIFIES.json](ENVIRONNEMENTS_VERIFIES.json) : environnements observés ; les traitements ArcPy requièrent les licences Esri appropriées.
- [Paramètres du projet](../config/project.yaml) et [scénarios](../config/scenarios.yaml) : classes, grilles et hypothèses.
- [Adaptations publiques](ADAPTATIONS_PUBLICATION.json) et [empreintes de référence](BASELINE_PUBLICATION.json) : distinction entre les copies diffusées et les sources historiques.

Les rasters, bases SIG, géométries d’apprentissage et documents à diffusion limitée ne sont pas inclus. Une empreinte identifie une édition sans garantir son accès futur. Les sources institutionnelles et licences inconnues restent nulles ; aucune provenance n’est inventée.

Les licences MIT et CC BY 4.0 concernent les contributions originales définies dans [LICENSE.md](../LICENSE.md), pas les données sources externes. Le champ historique `public_redistribution_authorized_by_this_delivery` du registre des dépendances concerne uniquement ces données externes, pas le code ou les textes publics.

Consulter [le bilan FAIR](../docs/FAIR_CHECKLIST.md), [la procédure d’accès](../docs/ACCES_AUX_DONNEES.md) et [les droits](../docs/DROITS_ET_LICENCES.md). Les géométries GEE et SIG ne sont pas toutes interchangeables : voir [la provenance des limites](../reproducibility/2026-11-27/PROVENANCE_LIMITES.json).
