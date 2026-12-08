# Chapitre 13 — Middleware et CORS

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── main.py        ← [MODIFIÉ] middleware de timing + CORS
```

Tous les codes vont dans **`todo_app/main.py`**.

---

## Objectifs

- Intercepter chaque requête/réponse avec un middleware.
- Comprendre le CORS et le configurer.
- Savoir ordonner les middlewares.

---

## 1. Qu'est-ce qu'un middleware ?

Un **middleware** est une fonction exécutée **pour chaque requête**, avant la route, et pour chaque réponse, après. On s'en sert pour : les journaux (logs), la mesure du temps, l'ajout d'en-têtes, l'authentification globale, la compression, etc.

**Fichier : `todo_app/main.py`**

```python
import time

from fastapi import FastAPI, Request

app = FastAPI()


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    response.headers["X-Process-Time"] = str(duration)
    return response
```

**Résultat attendu** : toute réponse contient un en-tête `X-Process-Time` (ex. `0.0003`).

- `call_next(request)` exécute la suite (autres middlewares + route) et renvoie la `Response`.
- On peut lire la requête **avant**, et modifier la réponse **après**.

## 2. Middlewares basés sur une classe

Pour des middlewares réutilisables, on implémente la classe `BaseHTTPMiddleware` :

**Fichier : `todo_app/main.py`**

```python
from fastapi import Request

# (import en haut du fichier)
from starlette.middleware.base import BaseHTTPMiddleware


class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        response.headers["X-Duration"] = str(time.perf_counter() - start)
        return response


app.add_middleware(TimingMiddleware)
```

**Résultat attendu** : les réponses portent aussi `X-Duration`.

`add_middleware` empile le middleware.

## 3. Le CORS

Le **CORS** (Cross-Origin Resource Sharing) permet à un navigateur d'autoriser des appels **entre origines différentes** (ex. front sur `http://localhost:3000` → API sur `http://localhost:8000`).

Sans configuration CORS, le navigateur bloque la réponse. On utilise `CORSMiddleware` :

**Fichier : `todo_app/main.py`**

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://example.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

| Paramètre | Rôle |
|-----------|------|
| `allow_origins` | Liste des origines autorisées (`["*"]` = toutes) |
| `allow_credentials` | Autorise cookies/authentification |
| `allow_methods` | Méthodes HTTP autorisées |
| `allow_headers` | En-têtes de requête autorisés |
| `expose_headers` | En-têtes de réponse visibles côté client |
| `max_age` | Durée de cache des pré-vols (secondes) |

### Pré-vol (preflight)

Pour les requêtes non simples, le navigateur envoie d'abord une requête `OPTIONS` (preflight). `CORSMiddleware` y répond automatiquement.

## 4. Comportement observé

- Origine **autorisée** (`Origin: http://example.com`) → la réponse contient `access-control-allow-origin: http://example.com`.
- Origine **non autorisée** (`Origin: http://evil.com`) → **aucun** en-tête `access-control-allow-origin` ; le navigateur bloque.
- `allow_credentials=True` : **ne pas** combiner avec `allow_origins=["*"]` (le navigateur refuse `*` avec des identifiants, *credentials*). Listez explicitement les origines.

**Résultats attendus**

```text
GET / (Origin: http://example.com)  -> access-control-allow-origin: http://example.com
GET / (Origin: http://evil.com)     -> (pas d'en-tête allow-origin)
OPTIONS / (preflight, origine OK)   -> 200 + allow-origin
```

## 5. Ordre des middlewares

Les middlewares s'exécutent en **piles** :

- Les derniers ajoutés sont les plus **externes**.
- Une requête traverse les middlewares dans l'ordre inverse d'ajout.

En pratique : placez le CORS **en dernier** pour qu'il enveloppe tout, et les middlewares de log/timing avant.

## 6. Exemple : journalisation

**Fichier : `todo_app/main.py`**

```python
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"→ {request.method} {request.url.path}")
    response = await call_next(request)
    print(f"← {response.status_code}")
    return response
```

**Résultat attendu** (console) :

```text
→ GET /items/
← 200
```

## Vérifier dans Swagger

Exécuter `GET /` dans `/docs`. Dans l'onglet des en-têtes de la réponse, vérifier
la présence de `X-Process-Time`.

CORS ne se teste pas depuis Swagger, car la requête part de la même origine que
l'API. Utiliser `curl` :

```bash
curl -i -H "Origin: http://example.com" http://127.0.0.1:8000/
```

## Points clés

- Un middleware s'exécute pour **chaque** requête/réponse.
- `@app.middleware("http")` ou `add_middleware(ClasseMiddleware)`.
- `CORSMiddleware` gère les appels entre origines (*cross-origin*) et les pré-vols.
- Avec des identifiants (*credentials*), listez les origines explicitement (pas `*`).
- Le CORS doit idéalement être ajouté **en dernier**.

---

Précédent : [Sécurité](12-securite.md) | Suivant : [Bases de données SQL](14-bases-de-donnees-sql.md)
