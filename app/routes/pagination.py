"""Pagination côté HTTP : lecture de ?page=&page_size= et liens de navigation."""
from typing import Any, Dict, Iterable, List, Optional

from flask import request, url_for

from app.errors import BadRequestError
from app.pagination import MAX_PAGE_SIZE, Page, PageRequest


def _positive_int(name: str, default: int, maximum: Optional[int] = None) -> int:
    raw = request.args.get(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError:
        value = 0
    if value < 1 or (maximum is not None and value > maximum):
        limit = f" and <= {maximum}" if maximum else ""
        raise BadRequestError(f"Query parameter '{name}' must be an integer >= 1{limit}.")
    return value


def get_page_request() -> PageRequest:
    defaults = PageRequest()
    return PageRequest(
        page=_positive_int("page", defaults.page),
        page_size=_positive_int("page_size", defaults.page_size, MAX_PAGE_SIZE),
    )


def get_filters(*names: str) -> Dict[str, str]:
    """Filtres texte présents et non vides dans la query string."""
    return {
        name: request.args[name].strip()
        for name in names
        if request.args.get(name, "").strip()
    }


def _page_link(page_number: int, page_size: int, link_args: Dict[str, Any]) -> dict:
    url = url_for(
        request.endpoint,
        **request.view_args,
        page=page_number,
        page_size=page_size,
        **link_args,
    )
    return {"uri": page_number, "url": url, "method": "GET"}


def paginated_body(
    page: Page,
    items_key: str,
    items: Iterable[dict],
    link_args: Optional[Dict[str, Any]] = None,
    **fields: Any,
) -> dict:
    """Corps JSON d'une liste paginée.

    `link_args` (filtres, instant…) est repris dans chaque lien pour que la navigation
    reste sur le même jeu de résultats.
    """
    link_args = link_args or {}

    def link(number: int, exists: bool = True) -> Optional[dict]:
        return _page_link(number, page.size, link_args) if exists else None

    links: Dict[str, Optional[dict]] = {
        "self": link(page.number),
        "first": link(1),
        # Au-delà de la dernière page, "previous" renvoie vers la dernière page existante.
        "previous": link(min(page.number - 1, page.total_pages), page.has_previous),
        "next": link(page.number + 1, page.has_next),
        "last": link(page.total_pages),
    }
    items_list: List[dict] = list(items)
    return {
        **fields,
        "count": page.total,
        "page": page.number,
        "page_size": page.size,
        "total_pages": page.total_pages,
        items_key: items_list,
        "links": links,
    }
