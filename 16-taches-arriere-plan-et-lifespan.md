# Chapitre 16 — Background tasks et lifespan

## Projet fil rouge — où en est-on ?

```text
todo_app/
└── app/
    └── main.py        ← [MODIFIÉ] BackgroundTasks + lifespan
```

Les codes s'ajoutent dans **`todo_app/app/main.py`** (ou dans un module importé).

> Comportement vérifié par `_checks/test_ch16.py`.

---

## Objectifs

- Exécuter des background tasks après l'envoi de la réponse (`BackgroundTasks`).
- Gérer le démarrage et l'arrêt de l'application (`lifespan`).
- Connaître les limites des background tasks.

---

## 1. `BackgroundTasks`

Certaines opérations (envoi d'e-mail, notification, écriture dans un journal, traitement d'image) ne doivent pas bloquer la réponse. `BackgroundTasks` les exécute **après** que la réponse a été renvoyée.

**Fichier : `todo_app/app/main.py`**

```python
from fastapi import BackgroundTasks, FastAPI

app = FastAPI()


def envoyer_email(message: str):
    # traitement long (SMTP, etc.)
    print(message)


@app.post("/notify/{email}")
def notify(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(envoyer_email, f"e-mail envoyé à {email}")
    return {"message": "accepté"}
```

**Résultat attendu** : `POST /notify/bob@example.com` → `200 {"message":"accepté"}` **immédiatement** ; l'e-mail part ensuite (ici, `envoyer_email` s'exécute après la réponse).

- `add_task(fonction, *args, **kwargs)` planifie l'appel.
- La background task tourne dans le même processus.

> Avec `TestClient`, les background tasks sont exécutées **avant** que le client reçoive la réponse (pratique pour tester).

## 2. `BackgroundTasks` et les fonctions asynchrones

`add_task` accepte des fonctions **synchrones** comme **asynchrones** :

**Fichier : `todo_app/app/main.py`**

```python
async def envoyer_email_async(message: str):
    ...


@app.post("/notify-async/{email}")
def notify_async(email: str, tasks: BackgroundTasks):
    tasks.add_task(envoyer_email_async, f"à {email}")
    return {"ok": True}
```

Une fonction synchrone est exécutée dans un pool de threads ; une fonction asynchrone dans la boucle d'événements.

## 3. Limites des background tasks

- Elles vivent dans le **même processus** : si le serveur redémarre, elles sont perdues.
- Elles ne sont **pas** réparties sur plusieurs processus de travail.
- Aucune nouvelle tentative (*retry*) automatique.
Pour des background tasks robustes (nouvelles tentatives, planification, plusieurs processus de travail), utilisez une **message queue** : Celery, RQ, Dramatiq, ARQ, etc.

## 4. `lifespan` : démarrage et arrêt

`lifespan` permet d'exécuter du code au démarrage (charger un modèle ML, ouvrir un pool de connexions) et à l'arrêt (fermer proprement).

**Fichier : `todo_app/app/main.py`**

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

state = {"started": False, "stopped": False, "logs": []}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- démarrage ---
    state["started"] = True
    yield
    # --- arrêt ---
    state["stopped"] = True


app = FastAPI(lifespan=lifespan)
```

- Le code **avant** `yield` s'exécute au démarrage.
- Le code **après** `yield` à l'arrêt.

**Résultat attendu** après démarrage : `GET /state` → `{"started":true,"stopped":false,...}` ; après arrêt, `stopped` passe à `true`.

## 5. Exemple : ressources partagées

**Fichier : `todo_app/app/main.py`**

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.modele = charger_modele()   # coûteux, une seule fois
    try:
        yield
    finally:
        app.state.modele = None           # libération


app = FastAPI(lifespan=lifespan)
```

On accède ensuite à `app.state.modele` dans les routes.

## 6. Anciens événements (dépréciés)

Avant `lifespan`, on utilisait `@app.on_event("startup")` et `@app.on_event("shutdown")`. Ces decorators sont **dépréciés** : préférez `lifespan`.

## 7. Tester le démarrage et l'arrêt

Avec `TestClient` en context manager, `lifespan` est déclenché :

**Fichier : `todo_app/tests/test_lifespan.py`**

```python
from fastapi.testclient import TestClient

from app.main import app, state

with TestClient(app) as client:
    assert state["started"] is True
    client.post("/notify/bob@example.com")
# à la sortie : le shutdown a eu lieu
assert state["stopped"] is True
```

**Résultat attendu** : les deux assertions passent.

## Vérifier dans Swagger

Tester dans `/docs` :

- `POST /notify/bob@example.com` : `{"message":"accepté"}` ;
- `GET /state` : les journaux contiennent l'envoi simulé.

Le serveur doit avoir démarré normalement pour que les événements de `lifespan`
aient eu lieu.

## Points clés

- `BackgroundTasks.add_task(...)` exécute du code **après** la réponse.
- Idéal pour e-mails, journaux, notifications non bloquantes.
- Pour des background tasks fiables réparties sur plusieurs processus : Celery, RQ, ARQ...
- `lifespan` gère démarrage (avant `yield`) et arrêt (après `yield`).
- `@app.on_event` est déprécié au profit de `lifespan`.

---

Précédent : [Structure d'application](15-structure-application.md) | Suivant : [Tests](17-tests.md)
