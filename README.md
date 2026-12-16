# School Management API

API REST en Python / Flask pour gérer des écoles, leurs étudiants et savoir
qui est présent à l'école à un instant donné.

## Installation et lancement

Prérequis : Python 3.9 ou plus récent (testé avec Python 3.14 et Flask 3.1.3).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py            # http://127.0.0.1:5000
```

## Base de données

Les données sont stockées dans une base **SQLite** (module `sqlite3` de Python, aucune
dépendance en plus). Le fichier `instance/school.db` est créé automatiquement au premier
lancement, avec le schéma décrit dans `app/schema.sql` :

| Table | Contenu |
|---|---|
| `schools` | `id`, `name` |
| `students` | `id`, `school_id` → `schools`, `first_name`, `last_name` |
| `schedules` | `student_id` → `students`, `day_index` (0 = lundi … 6 = dimanche), `arrival`, `departure` |

Supprimer une école supprime ses étudiants et leurs plannings (`ON DELETE CASCADE`).
Données de démonstration (5 écoles, 125 étudiants aux horaires variés) :

```bash
python seed.py            # ajoute les données
python seed.py --reset    # vide la base puis la peuple
```

Pour utiliser un autre fichier : `DATABASE_PATH=/chemin/vers/base.db python run.py`
(`DATABASE_PATH=:memory:` pour une base temporaire en mémoire).

## Documentation interactive (Swagger)

- **Swagger UI** : http://127.0.0.1:5000/docs — tester chaque endpoint depuis le navigateur
  (bouton « Try it out »). La page charge Swagger UI depuis un CDN : une connexion Internet est nécessaire.
- **Spécification OpenAPI 3** : http://127.0.0.1:5000/openapi.json — importable dans Postman, Insomnia…

## Endpoints

| Méthode | URI | Description | Codes |
|---|---|---|---|
| GET | `/` | Point d'entrée : liste des ressources et endpoints | 200 |
| GET | `/docs` | Documentation Swagger UI | 200 |
| GET | `/openapi.json` | Spécification OpenAPI 3 | 200 |
| POST | `/school` | Créer une école | 201, 415, 422 |
| GET | `/school` | Lister les écoles (paginé, filtre `?name=`) | 200, 400 |
| GET | `/school/<school_id>` | Consulter une école | 200, 404 |
| PUT / PATCH | `/school/<school_id>` | Modifier le nom d'une école | 200, 404, 415, 422 |
| DELETE | `/school/<school_id>` | Supprimer une école et ses étudiants | 204, 404 |
| POST | `/school/<school_id>/student` | Créer un étudiant | 201, 404, 415, 422 |
| GET | `/school/<school_id>/student` | Lister les étudiants (paginé, filtres `?first_name=`, `?last_name=`) | 200, 400, 404 |
| GET | `/school/<school_id>/student/<student_id>` | Consulter un étudiant | 200, 404 |
| PUT | `/school/<school_id>/student/<student_id>` | Remplacer toutes les données d'un étudiant | 200, 404, 415, 422 |
| PATCH | `/school/<school_id>/student/<student_id>` | Modifier seulement les champs envoyés | 200, 404, 415, 422 |
| DELETE | `/school/<school_id>/student/<student_id>` | Supprimer un étudiant | 204, 404 |
| GET | `/school/<school_id>/in` | Étudiants présents (déjà arrivés et pas encore partis), paginé | 200, 400, 404 |
| GET | `/school/<school_id>/out` | Étudiants absents (pas encore arrivés ou déjà partis), paginé | 200, 400, 404 |

Les créations renvoient `201 Created` avec un en-tête `Location` pointant vers la ressource,
les suppressions `204 No Content`.
Les erreurs sont toujours renvoyées en JSON : `{"error": "...", "message": "...", "details": {...}}`.
Une méthode non autorisée renvoie `405` avec l'en-tête `Allow` listant les méthodes acceptées.
Les URI fonctionnent avec ou sans `/` final (`/school` et `/school/` sont équivalents).

`/in` et `/out` utilisent l'heure de réception de la requête. Le paramètre optionnel
`?at=2026-12-16T10:30` (ISO 8601) permet d'interroger un autre instant.

Un étudiant est présent si `arrival <= heure < departure` pour le jour de la semaine concerné.

## Pagination

Les 4 listes (`/school`, `/school/<id>/student`, `/in`, `/out`) sont paginées :

- `?page=` : numéro de page, à partir de 1 (défaut `1`) ;
- `?page_size=` : résultats par page, de 1 à 100 (défaut `10`).

Une valeur invalide renvoie `400`. Au-delà de la dernière page, la liste est vide.
`count` donne le nombre **total** de résultats, `total_pages` le nombre de pages.
Le bloc `links` permet de naviguer ; `previous` et `next` valent `null` s'ils n'existent pas :

```json
"links": {
  "self":     {"uri": 2, "url": "/school?page=2&page_size=10&name=lycee", "method": "GET"},
  "first":    {"uri": 1, "url": "/school?page=1&page_size=10&name=lycee", "method": "GET"},
  "previous": {"uri": 1, "url": "/school?page=1&page_size=10&name=lycee", "method": "GET"},
  "next":     {"uri": 3, "url": "/school?page=3&page_size=10&name=lycee", "method": "GET"},
  "last":     {"uri": 3, "url": "/school?page=3&page_size=10&name=lycee", "method": "GET"}
}
```

Les filtres (`name`, `first_name`, `last_name` : « contient », sans tenir compte de la casse)
sont repris dans chaque lien. Pour `/in` et `/out`, les liens reprennent aussi l'instant `at`
utilisé : toutes les pages décrivent le même moment.

## Exemples

```bash
curl -X POST localhost:5000/school -H 'Content-Type: application/json' \
     -d '{"name": "ESATIC"}'

curl -X POST localhost:5000/school/<school_id>/student -H 'Content-Type: application/json' -d '{
  "first_name": "Jean",
  "last_name": "Kouassi",
  "schedule": [
    {"day": "monday",    "arrival": "08:00", "departure": "17:00"},
    {"day": "tuesday",   "arrival": "08:00", "departure": "17:00"},
    {"day": "wednesday", "arrival": "08:00", "departure": "12:00"},
    {"day": "thursday",  "arrival": "08:00", "departure": "17:00"},
    {"day": "friday",    "arrival": "08:00", "departure": "17:00"},
    {"day": "saturday",  "arrival": null,    "departure": null},
    {"day": "sunday",    "arrival": null,    "departure": null}
  ]
}'

curl -X PATCH localhost:5000/school/<school_id>/student/<student_id> \
     -H 'Content-Type: application/json' -d '{"first_name": "Paul"}'

curl -X DELETE localhost:5000/school/<school_id>/student/<student_id>

curl localhost:5000/school/<school_id>/in
curl "localhost:5000/school?name=lycee&page=2&page_size=5"
curl localhost:5000/school/<school_id>/out?at=2026-12-16T18:00
```

Le planning contient exactement 7 entrées, une par jour (`monday` … `sunday`), avec des heures
`HH:MM`. Un jour sans cours a `arrival` et `departure` à `null`.
L'arrivée doit précéder le départ dans la même journée : un horaire de nuit
(par exemple `22:00` → `06:00`) est refusé avec une erreur `422`.

Réponse de `/in` :

```json
{
  "school_id": "…",
  "status": "in",
  "at": "2026-12-16T10:00:00",
  "count": 1,
  "page": 1,
  "page_size": 10,
  "total_pages": 1,
  "students": [
    {"id": "…", "first_name": "Jean", "last_name": "Kouassi",
     "today": {"day": "wednesday", "arrival": "08:00", "departure": "12:00"}}
  ],
  "links": {
    "self":     {"uri": 1, "url": "/school/…/in?page=1&page_size=10&at=2026-12-16T10:00:00", "method": "GET"},
    "first":    {"uri": 1, "url": "/school/…/in?page=1&page_size=10&at=2026-12-16T10:00:00", "method": "GET"},
    "previous": null,
    "next":     null,
    "last":     {"uri": 1, "url": "/school/…/in?page=1&page_size=10&at=2026-12-16T10:00:00", "method": "GET"}
  }
}
```

## Architecture

```
app/
├── __init__.py          # application factory create_app()
├── container.py         # injection de dépendances (dépôts → services)
├── errors.py            # exceptions métier + gestionnaires d'erreurs JSON
├── pagination.py        # PageRequest / Page (indépendant de HTTP)
├── database.py          # connexion SQLite et création du schéma
├── schema.sql           # tables schools, students, schedules
├── docs/                # spécification OpenAPI (Swagger)
├── models/              # entités : School, Student, DailySchedule
├── validators/          # validation des corps de requête
├── repositories/        # accès aux données (requêtes SQL)
├── services/            # logique métier (écoles, étudiants, présence)
└── routes/              # Blueprints Flask (couche HTTP) + liens de pagination
run.py                   # lancement du serveur
seed.py                  # données de démonstration
```

Les routes ne contiennent aucune logique métier : elles lisent la requête, appellent un
service et sérialisent la réponse. Seuls les dépôts (`repositories/`) connaissent SQLite : on
peut changer de base de données sans toucher aux services ni aux routes.

## Workflow Git

- `master` : version rendue (branche par défaut)
- `develop` : branche d'intégration
- `feature/project-structure`, `feature/school`, `feature/student`, `feature/presence` :
  une branche par fonctionnalité demandée par l'énoncé

Chaque fonctionnalité a été développée sur sa propre branche puis fusionnée dans `develop`
avec `--no-ff`, puis `develop` dans `master`. Les branches des ajouts suivants (modification
et suppression, Swagger, correctifs) ont été supprimées après leur fusion : leur nom reste
visible dans les commits de fusion (`git log --graph`).
