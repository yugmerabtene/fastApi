# Projet — API de tâches avec MongoDB

Application FastAPI complète pour gérer des tâches, avec persistance MongoDB.
Elle accompagne les chapitres 20 et 21 du cours. Le code source est commenté
pour expliquer les choix de structure, les routes et les tests.

## Fonctionnalités

- créer, lire, modifier et supprimer des tâches ;
- filtrer par état, priorité minimale et recherche textuelle ;
- paginer les résultats ;
- calculer des statistiques ;
- vérifier toutes les routes dans Swagger UI ;
- tester sans serveur MongoDB avec `mongomock`.

## Structure

```text
todo_app_mongo/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── schemas.py
│   ├── main.py
│   └── routers/
│       ├── __init__.py
│       └── taches.py
├── tests/
│   └── test_taches.py
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## Prérequis

- Python 3.10+
- MongoDB 6 ou 7, ou un cluster MongoDB Atlas
- Facultatif : Docker

## Installation

```bash
cd todo_app_mongo
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Sous Windows :

```bat
cd todo_app_mongo
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

## Démarrer MongoDB

Avec Docker :

```bash
docker compose up -d
```

Avec un service local :

```bash
sudo systemctl start mongod
```

Avec Atlas, copier la chaîne de connexion dans `MONGO_URL`.

## Configuration

Les valeurs par défaut :

```text
MONGO_URL=mongodb://localhost:27017
MONGO_DB=todo_app
```

Pour les modifier :

```bash
export MONGO_URL="mongodb://localhost:27017"
export MONGO_DB="todo_app"
```

Sous Windows PowerShell :

```powershell
$env:MONGO_URL = "mongodb://localhost:27017"
$env:MONGO_DB = "todo_app"
```

## Lancer l'application

```bash
uvicorn app.main:app --reload
```

Ouvrir <http://127.0.0.1:8000/docs>.

## Routes

| Méthode | Chemin | Description |
|---------|--------|-------------|
| `GET` | `/` | message d'accueil |
| `GET` | `/health` | état de la connexion |
| `POST` | `/taches/` | créer une tâche |
| `GET` | `/taches/` | lister et filtrer |
| `GET` | `/taches/stats` | statistiques |
| `GET` | `/taches/{id}` | lire une tâche |
| `PATCH` | `/taches/{id}` | modifier une tâche |
| `DELETE` | `/taches/{id}` | supprimer une tâche |

## Vérifier dans Swagger

1. `POST /taches/` avec :

```json
{
  "titre": "Apprendre MongoDB",
  "description": "CRUD avec PyMongo",
  "priorite": 3
}
```

2. Copier l'`id` de la réponse.
3. `GET /taches/{id}` avec cet identifiant.
4. `GET /taches/?terminee=false`.
5. `PATCH /taches/{id}` avec `{"terminee": true}`.
6. `GET /taches/stats`.
7. `DELETE /taches/{id}`.

## Tests

Les tests remplacent MongoDB par `mongomock` :

```bash
python -m pytest tests -q
```

Résultat attendu : `7 passed`.

## Passer en production

- Utiliser un replica set ou Atlas.
- Activer l'authentification MongoDB.
- Ne pas exposer le port `27017`.
- Stocker les secrets dans des variables d'environnement.
- Servir l'API derrière HTTPS.
- Mettre en place des sauvegardes et de la supervision.
