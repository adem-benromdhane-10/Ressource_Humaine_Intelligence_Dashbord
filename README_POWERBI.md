# Projet Power BI — Ressources humaines

## Projet principal à ouvrir

Ouvre **`HR Report-main(git).pbip`** dans Power BI Desktop. C'est le projet Power BI suivi par Git.

- `HR Report-main(git).Report/` contient les pages et les visuels du rapport.
- `HR Report-main(git).SemanticModel/` contient les tables, mesures, relations et requêtes du modèle, dont les dates estimées.
- `DATA/` contient les quatre fichiers CSV lus par Power Query. Le paramètre `pDataFolderPath` dans `definition/model.tmdl` indique le dossier DATA. Si tu clones le projet à un autre emplacement, adapte ce paramètre au chemin local de DATA.
- `Archives-PBIX/` conserve les trois fichiers `.pbix` autonomes présents auparavant à la racine. Ils sont gardés comme copies et ne sont pas synchronisés avec le projet PBIP.

## Branches Git

- `feature/modelisation-rh` : travail sur le modèle de données.
- `feature/design-dashboard` : travail sur les visuels, avec les changements du modèle déjà intégrés.
- `main` : branche principale, avec les changements de modélisation et l'organisation du projet.

Pour le travail du binôme sur le tableau de bord, utiliser `feature/design-dashboard`.
