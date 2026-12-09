# Cours complet FastAPI

Cours structuré en chapitres sur **FastAPI**, le framework web Python moderne et rapide (haute performance), fondé sur les standards **OpenAPI** et **JSON Schema**, dont la documentation est disponible sur <https://fastapi.tiangolo.com/learn/>.

Chaque chapitre est autonome, contient des explications, des exemples de code exécutables et des points clés à retenir.

Ce cours fait partie d'un parcours en deux temps. Il suppose les bases du
[cours Python](https://github.com/yugmerabtene/python) et approfondit le web, les
API HTTP et les bases de données. Les deux cours gardent des projets séparés : le
distributeur reste dans le cours Python, l'API de tâches reste ici.

Les vérifications se font directement dans **Swagger UI**, la documentation
interactive générée par FastAPI, sans installer d'outil externe. Le
[guide VSCode et Swagger](00-guide-vscode-swagger.md) détaille la préparation de
l'environnement et l'usage de Swagger.

---

## Convention terminologique

Les termes techniques sont conservés en anglais, avec une phrase française
autour : `query parameters`, `path parameters`, `request body`, `response model`,
`dependency injection`, `background tasks`, `serialization`, `hashing`,
`routing`, `context manager`. Cette convention évite les calques et aligne le
vocabulaire sur la documentation FastAPI.

## Prérequis

- Python 3.8+ (3.10+ recommandé)
- Connaissances de base en Python (fonctions, types, classes)
- Notions de HTTP (méthodes GET/POST, statuts, JSON)

## Installation rapide

```bash
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
# .venv\Scripts\activate       # Windows

pip install "fastapi[standard]"
```

Démarrer le serveur de développement :

```bash
fastapi dev main.py
```

Ou avec Uvicorn directement :

```bash
uvicorn main:app --reload
```

---

## Plan du cours

### Démarrage

| # | Chapitre | Contenu |
|---|----------|---------|
| 00 | [Guide VSCode et Swagger](00-guide-vscode-swagger.md) | Installation, environnement virtuel, lancement, vérification des routes |

### Partie 1 — Fondamentaux

| # | Chapitre | Contenu |
|---|----------|---------|
| 01 | [Introduction](01-introduction.md) | Qu'est-ce que FastAPI, pourquoi l'utiliser, écosystème |
| 02 | [Premiers pas](02-premiers-pas.md) | Première application, routes, serveur de développement, documentation automatique |
| 03 | [Path parameters](03-parametres-de-chemin.md) | Path parameters, types, ordre des routes |
| 04 | [Query parameters](04-parametres-de-requete.md) | Query parameters, valeurs par défaut, booléens |
| 05 | [Request body](05-corps-de-requete.md) | Request body, modèles Pydantic |

### Partie 2 — Validation et modèles

| # | Chapitre | Contenu |
|---|----------|---------|
| 06 | [Validations avancées](06-validations-avancees.md) | Query, Path, contraintes, métadonnées, alias |
| 07 | [Modèles Pydantic](07-modeles-pydantic.md) | Modèles imbriqués, Field, types, exemples |
| 08 | [Modèles de réponse](08-modeles-de-reponse.md) | response_model, filtrage, codes de statut, modèles supplémentaires |
| 09 | [Gestion des erreurs](09-gestion-des-erreurs.md) | HTTPException, gestionnaires personnalisés |

### Partie 3 — Entrées et sorties

| # | Chapitre | Contenu |
|---|----------|---------|
| 10 | [Formulaires et fichiers](10-formulaires-et-fichiers.md) | Données de formulaire, envoi de fichiers, en-têtes et cookies |
| 11 | [Dependencies](11-dependances.md) | Dependency injection, sub-dependencies, sécurité |
| 12 | [Sécurité](12-securite.md) | OAuth2, JWT, mot de passe, portées (*scopes*) |

### Partie 4 — Application et infrastructure

| # | Chapitre | Contenu |
|---|----------|---------|
| 13 | [Middleware et CORS](13-middleware-et-cors.md) | Intergiciels, CORS, requêtes entre origines différentes |
| 14 | [Bases de données SQL](14-bases-de-donnees-sql.md) | SQLAlchemy, sessions, CRUD, migrations |
| 15 | [Structure d'application](15-structure-application.md) | APIRouter, organisation multi-fichiers |
| 16 | [Background tasks et lifespan](16-taches-arriere-plan-et-lifespan.md) | BackgroundTasks, événements de démarrage et d'arrêt |
| 17 | [Tests](17-tests.md) | TestClient, pytest, tests d'intégration |

### Partie 5 — Performance et mise en production

| # | Chapitre | Contenu |
|---|----------|---------|
| 18 | [Async / await](18-async.md) | async def, concurrence, bonnes pratiques |
| 19 | [Déploiement](19-deploiement.md) | Uvicorn, Gunicorn, Docker, HTTPS, proxy inverse |

### Partie 6 — MongoDB et projet

| # | Chapitre | Contenu |
|---|----------|---------|
| 20 | [MongoDB](20-mongodb.md) | PyMongo, documents, ObjectId, CRUD, index, agrégation |
| 21 | [Projet : API de tâches avec MongoDB](21-projet-taches-mongodb.md) | Application complète, Swagger, tests, production |

Le code du projet MongoDB se trouve dans [`todo_app_mongo/`](todo_app_mongo/) avec
un [README](todo_app_mongo/README.md) pour l'installation et l'exécution.

---

## Comment suivre ce cours

1. Suis le [guide VSCode et Swagger](00-guide-vscode-swagger.md) pour préparer l'environnement.
2. Lis les chapitres dans l'ordre : chaque chapitre s'appuie sur les précédents.
3. Crée le projet `todo_app/` au chapitre 02, puis **ajoute/modifie les fichiers indiqués** dans chaque chapitre.
4. Ouvre <http://127.0.0.1:8000/docs> après chaque modification pour voir la documentation interactive (Swagger UI) évoluer.
5. Termine chaque chapitre par la section **Points clés**.

### Conventions de lecture

Chaque chapitre utilise trois repères pour assurer le suivi du projet :

- **Projet fil rouge** (en tête de chapitre) : l'arborescence à jour, avec `[NOUVEAU]` / `[MODIFIÉ]` sur les fichiers du chapitre.
- **Fichier : `chemin/fichier.py`** (au-dessus de chaque code) : le fichier exact où coller le code.
- **Résultat attendu** (après les codes) : la sortie réelle (JSON, statut HTTP, console) que vous devez observer.
- **Vérifier dans Swagger** (dans les chapitres concernés) : les manipulations à faire dans `/docs`.

## Projet fil rouge

Au fil du cours, nous construisons une API de gestion de tâches dans `todo_app/`.
Elle démarre dans un seul `main.py`, ajoute des validations, de la sécurité, une
base SQL, puis est **restructurée en package `app/`** (chapitre 15) avec tests et
déploiement.

À partir du chapitre 20, une **variante MongoDB** est construite dans
`todo_app_mongo/` pour ne pas casser l'exemple SQL. Le chapitre 21 l'utilise pour
le projet final.

Évolution de l'architecture :

```text
Ch. 02-13          Ch. 14 (SQL)         Ch. 15+ (package)
todo_app/          todo_app/            todo_app/
└── main.py        ├── main.py          ├── app/
                   ├── database.py      │   ├── main.py
                   ├── models.py        │   ├── database.py
                   └── schemas.py       │   ├── models.py
                                        │   ├── schemas.py
                                        │   └── routers/
                                        ├── tests/
                                        ├── requirements.txt
                                        └── Dockerfile

Ch. 20-21 (MongoDB)
todo_app_mongo/
└── app/
    ├── main.py
    ├── database.py
    ├── schemas.py
    └── routers/
        └── taches.py
```

---

## Vérification du code (tous les exemples sont testés)

Chaque exemple de code du cours a été **exécuté et testé localement** via un ensemble de tests dans le dossier [`_checks/`](_checks/). Un fichier de test correspond à chaque chapitre (`test_ch01.py` … `test_ch19.py`), plus `test_ch14_files.py` pour l'architecture multi-fichiers SQL et `test_ch20_mongo.py` pour le projet MongoDB. Ils vérifient le comportement réel de l'API avec `TestClient` (statuts HTTP, corps JSON, validation, etc.).

Environnement validé :

| Paquet | Version |
|--------|---------|
| Python | 3.12.3 |
| fastapi | 0.165.2 |
| pydantic | 2.14.4 |
| starlette | 1.10.0 |
| uvicorn | 0.56.0 |
| sqlalchemy | 2.1.10 |
| python-multipart | 0.0.34 |
| passlib / bcrypt | 1.9.6 / 5.1.0 |
| pyjwt | 2.15.1 |
| pymongo | 4.20.2 |
| mongomock | 4.3.0 |
| httpx | 0.29.0 |
| pytest | 9.2.0 |

Reproduire la vérification :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Lancer toute la suite de tests (chapitres + architecture SQL + projet MongoDB)
pytest _checks -q
```

Résultat attendu : `21 passed`.

Le projet MongoDB possède en plus ses propres tests, qui utilisent `mongomock` :

```bash
cd todo_app_mongo
python -m pytest tests -q
```

Résultat attendu : `7 passed`.

> Notes issues des tests réels (adaptations par rapport aux anciens exemples de la doc) :
> - Les listes de query parameters doivent utiliser `Query(default=...)` (un simple `= None` ne lit pas les valeurs répétées sur FastAPI 0.165).
> - Un unique `Body(...)` attend la valeur brute ; utilisez `Body(..., embed=True)` pour recevoir `{"cle": valeur}`.
> - La constante de statut `422` s'appelle désormais `HTTP_422_UNPROCESSABLE_CONTENT` (l'ancienne `..._ENTITY` est dépréciée mais vaut toujours `422`).
