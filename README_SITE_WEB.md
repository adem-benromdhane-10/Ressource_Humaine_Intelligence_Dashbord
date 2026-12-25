# Lancer le site HR Intelligence (branche `interface`)

Le site tourne **en local** sur votre PC : il faut démarrer deux programmes, l'API (Python) et le site (React).

## 1. Ce qu'il faut installer (une seule fois)

| Outil | Vérification | Remarque |
|---|---|---|
| Git + GitHub Desktop | — | pour récupérer le code |
| Python | `python --version` | idéalement la même version que Salma (3.14) |
| Node.js | `node --version` | version récente (22 ou plus) |

## 2. Récupérer le code

Dans GitHub Desktop :
1. Si le dépôt n'est pas encore sur votre PC : **File > Clone repository**, choisissez-le, puis **Clone**.
2. Cliquez sur **Fetch origin**.
3. Cliquez sur **Current Branch**, choisissez **interface**.
4. Si le bouton propose **Pull origin**, cliquez dessus.

## 3. Démarrer l'API (terminal 1)

Dans VS Code (**Terminal > New Terminal**), depuis le dossier du dépôt :

```
cd hr-api
python -m pip install -r requirements.txt
python create_user.py creer votrenom --role admin
python -m uvicorn main:app --reload --port 8000
```

- La commande `create_user.py` demande un mot de passe (10 caractères minimum, saisie masquée).
  **Chaque personne crée son propre compte** : les comptes sont stockés dans `hr_users.db`, volontairement
  absent de GitHub.
- Attendez `Application startup complete.` et laissez ce terminal ouvert.

## 4. Démarrer le site (terminal 2)

Ouvrez un second terminal (bouton `+`) :

```
cd hr-frontend
npm install
npm run dev
```

Sous PowerShell, si Windows refuse `npm` (« exécution de scripts désactivée »), tapez `npm.cmd` à la place de `npm`.
`npm install` n'est nécessaire que la première fois (ou si `package.json` change).

## 5. Ouvrir le site

Navigateur : **http://localhost:5173** puis connexion avec le compte créé à l'étape 3.

| Rôle | Accès |
|---|---|
| `admin` | tout |
| `hr` | tout, y compris les noms d'employés (page Indemnité) |
| `manager` | tout sauf les noms d'employés |

Pour créer d'autres comptes : `python create_user.py creer nom --role hr` (ou `manager`).

## En cas de problème

| Symptôme | Solution |
|---|---|
| `Could not import module "main"` | le terminal n'est pas dans `hr-api` |
| `vite n'est pas reconnu` | lancer `npm install` dans `hr-frontend` |
| Le site affiche « API injoignable » | le terminal 1 (API) n'est pas lancé |
| Erreur 503 « Données introuvables » | lancer `python data-prep/prepare_dashboard_data.py` à la racine du dépôt |
| Erreur « Chargement du modèle v2 impossible » | version de scikit-learn différente : `python -m pip install scikit-learn==1.9.0`, sinon réentraîner avec `python ml-v2/train_full_model.py` |
| Port 8000 déjà utilisé | arrêter l'ancien processus, ou lancer l'API sur un autre port |

## Ce qui n'est volontairement pas dans GitHub

`hr_users.db` (comptes), `hr-api/.jwt_secret` (clé de signature des sessions), `node_modules/`, `__pycache__/`.
Ne jamais les ajouter au dépôt.

## Organisation du dépôt

```
DATA/                données brutes + DATA/web (données préparées pour le site)
data-prep/           script qui reproduit les transformations Power Query
ml-v2/               entraînement et modèle de prédiction (17 variables)
hr-api/              API Python (dashboard, prédiction, connexion)
hr-frontend/         site React
hr-backend/          backend Java de la prédiction v1 (non utilisé par le site)
```
