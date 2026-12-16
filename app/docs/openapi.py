"""Spécification OpenAPI 3 de l'API, servie sur /openapi.json et affichée par Swagger UI sur /docs."""
from app.models.student import WEEKDAYS
from app.pagination import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE


def _ref(name: str) -> dict:
    return {"$ref": f"#/components/schemas/{name}"}


def _json(schema: dict, description: str) -> dict:
    return {"description": description, "content": {"application/json": {"schema": schema}}}


def _error(name: str) -> dict:
    return {"$ref": f"#/components/responses/{name}"}


def _body(schema_name: str) -> dict:
    return {"required": True, "content": {"application/json": {"schema": _ref(schema_name)}}}


SCHOOL_ID = {"$ref": "#/components/parameters/SchoolId"}
STUDENT_ID = {"$ref": "#/components/parameters/StudentId"}
NO_CONTENT = {"description": "Ressource supprimée (aucun contenu)."}
LOCATION_HEADER = {
    "Location": {"description": "URI de la ressource créée.", "schema": {"type": "string"}}
}

TIME = {"type": "string", "pattern": "^\\d{2}:\\d{2}$", "nullable": True, "example": "08:00"}

def _paginated(items_key: str, items_schema: dict, **fields: dict) -> dict:
    """Schéma d'une liste paginée : champs propres + count, page, liens."""
    return {
        "type": "object",
        "properties": {
            **fields,
            "count": {"type": "integer", "description": "Nombre total de résultats.", "example": 25},
            "page": {"type": "integer", "example": 2},
            "page_size": {"type": "integer", "example": DEFAULT_PAGE_SIZE},
            "total_pages": {"type": "integer", "example": 3},
            items_key: {"type": "array", "items": items_schema},
            "links": _ref("PaginationLinks"),
        },
    }


SCHEMAS = {
    "PageLink": {
        "type": "object",
        "nullable": True,
        "properties": {
            "uri": {"type": "integer", "description": "Numéro de la page cible.", "example": 3},
            "url": {"type": "string", "example": "/school?page=3&page_size=10&name=lycee"},
            "method": {"type": "string", "enum": ["GET"]},
        },
    },
    "PaginationLinks": {
        "type": "object",
        "description": "Liens de navigation ; `previous` / `next` valent null s'ils n'existent pas.",
        "properties": {
            name: _ref("PageLink") for name in ("self", "first", "previous", "next", "last")
        },
    },
    "Error": {
        "type": "object",
        "required": ["error", "message"],
        "properties": {
            "error": {"type": "string", "example": "validation_error"},
            "message": {"type": "string", "example": "Invalid student payload."},
            "details": {
                "type": "object",
                "additionalProperties": {"type": "string"},
                "example": {"first_name": "This field is required and must be a non-empty string."},
            },
        },
    },
    "SchoolInput": {
        "type": "object",
        "required": ["name"],
        "properties": {"name": {"type": "string", "minLength": 1, "example": "ESATIC"}},
    },
    "School": {
        "type": "object",
        "properties": {
            "id": {"type": "string", "format": "uuid"},
            "name": {"type": "string", "example": "ESATIC"},
        },
    },
    "SchoolList": _paginated("schools", _ref("School")),
    "DailySchedule": {
        "type": "object",
        "description": (
            "Horaires théoriques d'un jour. `arrival` et `departure` à null = pas de cours ce jour-là. "
            "`arrival` doit être strictement avant `departure` dans la même journée "
            "(un horaire de nuit comme 22:00 → 06:00 est refusé)."
        ),
        "required": ["day", "arrival", "departure"],
        "properties": {
            "day": {"type": "string", "enum": list(WEEKDAYS)},
            "arrival": TIME,
            "departure": {**TIME, "example": "17:00"},
        },
    },
    "Schedule": {
        "type": "array",
        "description": "Exactement 7 entrées, une par jour de la semaine.",
        "minItems": 7,
        "maxItems": 7,
        "items": _ref("DailySchedule"),
        "example": [
            {"day": day, "arrival": "08:00", "departure": "17:00"} for day in WEEKDAYS[:5]
        ]
        + [{"day": day, "arrival": None, "departure": None} for day in WEEKDAYS[5:]],
    },
    "StudentInput": {
        "type": "object",
        "required": ["first_name", "last_name", "schedule"],
        "properties": {
            "first_name": {"type": "string", "minLength": 1, "example": "Jean"},
            "last_name": {"type": "string", "minLength": 1, "example": "Kouassi"},
            "schedule": _ref("Schedule"),
        },
    },
    "StudentPatch": {
        "type": "object",
        "description": "Au moins un des champs doit être fourni.",
        "minProperties": 1,
        "properties": {
            "first_name": {"type": "string", "minLength": 1, "example": "Paul"},
            "last_name": {"type": "string", "minLength": 1},
            "schedule": _ref("Schedule"),
        },
    },
    "Student": {
        "type": "object",
        "properties": {
            "id": {"type": "string", "format": "uuid"},
            "school_id": {"type": "string", "format": "uuid"},
            "first_name": {"type": "string", "example": "Jean"},
            "last_name": {"type": "string", "example": "Kouassi"},
            "schedule": _ref("Schedule"),
        },
    },
    "StudentList": _paginated(
        "students", _ref("Student"), school_id={"type": "string", "format": "uuid"}
    ),
    "PresenceReport": _paginated(
        "students",
        {
            "type": "object",
            "properties": {
                "id": {"type": "string", "format": "uuid"},
                "first_name": {"type": "string"},
                "last_name": {"type": "string"},
                "today": _ref("DailySchedule"),
            },
        },
        school_id={"type": "string", "format": "uuid"},
        status={"type": "string", "enum": ["in", "out"]},
        at={"type": "string", "format": "date-time", "example": "2026-12-16T10:00:00"},
    ),
}

PAGE_PARAMETERS = [
    {"$ref": "#/components/parameters/Page"},
    {"$ref": "#/components/parameters/PageSize"},
]


def _contains_filter(name: str, description: str) -> dict:
    return {
        "name": name,
        "in": "query",
        "required": False,
        "description": f"{description} (contient, insensible à la casse). Repris dans les liens.",
        "schema": {"type": "string"},
    }


AT_PARAMETER = {
    "name": "at",
    "in": "query",
    "required": False,
    "description": (
        "Instant à évaluer (ISO 8601). Par défaut : heure de réception de la requête. "
        "Les liens de pagination reprennent l'instant utilisé."
    ),
    "schema": {"type": "string", "format": "date-time", "example": "2026-12-16T10:30:00"},
}


def _presence(status: str, summary: str) -> dict:
    return {
        "get": {
            "tags": ["Presence"],
            "summary": summary,
            "operationId": f"students_{status}",
            "parameters": [SCHOOL_ID, AT_PARAMETER, *PAGE_PARAMETERS],
            "responses": {
                "200": _json(_ref("PresenceReport"), "Nombre et liste des étudiants."),
                "400": _error("BadRequest"),
                "404": _error("NotFound"),
            },
        }
    }


PATHS = {
    "/": {
        "get": {
            "tags": ["API"],
            "summary": "Point d'entrée : liste des ressources et endpoints",
            "operationId": "index",
            "responses": {"200": {"description": "Description de l'API."}},
        }
    },
    "/school": {
        "post": {
            "tags": ["Schools"],
            "summary": "Créer une école",
            "operationId": "create_school",
            "requestBody": _body("SchoolInput"),
            "responses": {
                "201": {**_json(_ref("School"), "École créée."), "headers": LOCATION_HEADER},
                "400": _error("BadRequest"),
                "415": _error("UnsupportedMediaType"),
                "422": _error("ValidationError"),
            },
        },
        "get": {
            "tags": ["Schools"],
            "summary": "Lister les écoles",
            "operationId": "list_schools",
            "parameters": [_contains_filter("name", "Filtre sur le nom"), *PAGE_PARAMETERS],
            "responses": {
                "200": _json(_ref("SchoolList"), "Page d'écoles."),
                "400": _error("BadRequest"),
            },
        },
    },
    "/school/{school_id}": {
        "parameters": [SCHOOL_ID],
        "get": {
            "tags": ["Schools"],
            "summary": "Consulter une école",
            "operationId": "get_school",
            "responses": {"200": _json(_ref("School"), "L'école."), "404": _error("NotFound")},
        },
        "put": {
            "tags": ["Schools"],
            "summary": "Modifier le nom d'une école",
            "operationId": "replace_school",
            "requestBody": _body("SchoolInput"),
            "responses": {
                "200": _json(_ref("School"), "École modifiée."),
                "404": _error("NotFound"),
                "415": _error("UnsupportedMediaType"),
                "422": _error("ValidationError"),
            },
        },
        "patch": {
            "tags": ["Schools"],
            "summary": "Modifier le nom d'une école (identique à PUT)",
            "operationId": "patch_school",
            "requestBody": _body("SchoolInput"),
            "responses": {
                "200": _json(_ref("School"), "École modifiée."),
                "404": _error("NotFound"),
                "415": _error("UnsupportedMediaType"),
                "422": _error("ValidationError"),
            },
        },
        "delete": {
            "tags": ["Schools"],
            "summary": "Supprimer une école et tous ses étudiants",
            "operationId": "delete_school",
            "responses": {"204": NO_CONTENT, "404": _error("NotFound")},
        },
    },
    "/school/{school_id}/student": {
        "parameters": [SCHOOL_ID],
        "post": {
            "tags": ["Students"],
            "summary": "Créer un étudiant avec son emploi du temps hebdomadaire",
            "operationId": "create_student",
            "requestBody": _body("StudentInput"),
            "responses": {
                "201": {**_json(_ref("Student"), "Étudiant créé."), "headers": LOCATION_HEADER},
                "400": _error("BadRequest"),
                "404": _error("NotFound"),
                "415": _error("UnsupportedMediaType"),
                "422": _error("ValidationError"),
            },
        },
        "get": {
            "tags": ["Students"],
            "summary": "Lister les étudiants d'une école",
            "operationId": "list_students",
            "parameters": [
                _contains_filter("first_name", "Filtre sur le prénom"),
                _contains_filter("last_name", "Filtre sur le nom"),
                *PAGE_PARAMETERS,
            ],
            "responses": {
                "200": _json(_ref("StudentList"), "Page d'étudiants."),
                "400": _error("BadRequest"),
                "404": _error("NotFound"),
            },
        },
    },
    "/school/{school_id}/student/{student_id}": {
        "parameters": [SCHOOL_ID, STUDENT_ID],
        "get": {
            "tags": ["Students"],
            "summary": "Consulter un étudiant",
            "operationId": "get_student",
            "responses": {"200": _json(_ref("Student"), "L'étudiant."), "404": _error("NotFound")},
        },
        "put": {
            "tags": ["Students"],
            "summary": "Remplacer toutes les données d'un étudiant",
            "operationId": "replace_student",
            "requestBody": _body("StudentInput"),
            "responses": {
                "200": _json(_ref("Student"), "Étudiant remplacé."),
                "404": _error("NotFound"),
                "415": _error("UnsupportedMediaType"),
                "422": _error("ValidationError"),
            },
        },
        "patch": {
            "tags": ["Students"],
            "summary": "Modifier seulement les champs envoyés",
            "operationId": "patch_student",
            "requestBody": _body("StudentPatch"),
            "responses": {
                "200": _json(_ref("Student"), "Étudiant modifié."),
                "404": _error("NotFound"),
                "415": _error("UnsupportedMediaType"),
                "422": _error("ValidationError"),
            },
        },
        "delete": {
            "tags": ["Students"],
            "summary": "Supprimer un étudiant",
            "operationId": "delete_student",
            "responses": {"204": NO_CONTENT, "404": _error("NotFound")},
        },
    },
    "/school/{school_id}/in": _presence(
        "in", "Étudiants présents à l'école (déjà arrivés et pas encore partis)"
    ),
    "/school/{school_id}/out": _presence(
        "out", "Étudiants absents (pas encore arrivés ou déjà partis)"
    ),
}


def build_openapi_spec() -> dict:
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "School Management API",
            "version": "1.0.0",
            "description": (
                "API REST de gestion d'écoles et d'étudiants. `/in` et `/out` indiquent "
                "qui est présent ou absent selon l'heure de réception de la requête."
            ),
        },
        "tags": [
            {"name": "API"},
            {"name": "Schools", "description": "Écoles"},
            {"name": "Students", "description": "Étudiants d'une école"},
            {"name": "Presence", "description": "Présence à un instant donné"},
        ],
        "paths": PATHS,
        "components": {
            "schemas": SCHEMAS,
            "parameters": {
                "Page": {
                    "name": "page",
                    "in": "query",
                    "required": False,
                    "description": "Numéro de page (à partir de 1).",
                    "schema": {"type": "integer", "minimum": 1, "default": 1},
                },
                "PageSize": {
                    "name": "page_size",
                    "in": "query",
                    "required": False,
                    "description": "Nombre de résultats par page.",
                    "schema": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": MAX_PAGE_SIZE,
                        "default": DEFAULT_PAGE_SIZE,
                    },
                },
                "SchoolId": {
                    "name": "school_id",
                    "in": "path",
                    "required": True,
                    "schema": {"type": "string", "format": "uuid"},
                },
                "StudentId": {
                    "name": "student_id",
                    "in": "path",
                    "required": True,
                    "schema": {"type": "string", "format": "uuid"},
                },
            },
            "responses": {
                "BadRequest": _json(_ref("Error"), "Requête mal formée (JSON invalide, paramètre `at`, `page` ou `page_size` invalide…)."),
                "NotFound": _json(_ref("Error"), "Ressource introuvable."),
                "UnsupportedMediaType": _json(_ref("Error"), "Le Content-Type doit être application/json."),
                "ValidationError": _json(_ref("Error"), "Données invalides (détail par champ dans `details`)."),
            },
        },
    }
