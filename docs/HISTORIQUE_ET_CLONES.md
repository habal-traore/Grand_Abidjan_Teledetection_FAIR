# Historique et clones après nettoyage

Le 28 novembre 2026, les trois branches du dépôt ont été réécrites pour retirer les coordonnées d’apprentissage non autorisées à la redistribution publique et les racines locales des rapports. Les travaux publics actuels sont conservés. Les anciennes versions privées sont retirées de l’ascendance des branches ; l’historique complet, ses messages, auteurs et dates restent uniquement dans la sauvegarde locale. Les identifiants des commits affectés changent ; les anciens liens ne sont plus les références de travail.

## Repartir d’une copie propre

Cloner le dépôt dans un nouveau dossier :

```powershell
git clone https://github.com/habal-traore/Grand_Abidjan_Teledetection_FAIR.git Grand_Abidjan_FAIR_nettoye
cd Grand_Abidjan_FAIR_nettoye
python validate_delivery.py
```

Ne pas fusionner un ancien clone ou republier une ancienne branche : cela réintroduirait l’historique retiré. Conserver les modifications locales utiles séparément et les réappliquer après contrôle dans la nouvelle copie. Les sauvegardes antérieures contiennent encore les données retirées ; elles ne doivent pas être publiées.

## Limites de l’effacement sur GitHub

La mise à jour des branches ne supprime pas automatiquement les références internes des pull requests ou les vues en cache. Les pull requests nº 1 et nº 2 sont concernées par la réécriture. La branche du manuel est conservée ; une pull request fermée ou un ancien diff peut néanmoins garder des références aux anciens objets.

GitHub documente le déréférencement des pull requests, la collecte des objets et la suppression des vues en cache par son support : [suppression des données sensibles d’un dépôt](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). Les références `refs/pull/` ne sont pas modifiables par un push utilisateur. Une demande au support reste à traiter ; le nettoyage des branches ne constitue donc pas une attestation d’effacement complet sur les serveurs ou dans les copies de tiers.

Les empreintes historiques des données restent des identifiants de provenance ; elles ne fournissent ni les données ni une autorisation de les redistribuer.
