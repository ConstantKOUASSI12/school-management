"""Dépôt générique en mémoire, thread-safe."""
from threading import Lock
from typing import Dict, Generic, List, Optional, Protocol, TypeVar


class Identifiable(Protocol):
    id: str


T = TypeVar("T", bound=Identifiable)


class InMemoryRepository(Generic[T]):
    def __init__(self) -> None:
        self._items: Dict[str, T] = {}
        self._lock = Lock()

    def save(self, item: T) -> T:
        """Crée ou remplace l'élément portant le même identifiant."""
        with self._lock:
            self._items[item.id] = item
        return item

    def get(self, item_id: str) -> Optional[T]:
        with self._lock:
            return self._items.get(item_id)

    def list(self) -> List[T]:
        with self._lock:
            return list(self._items.values())

    def remove(self, item_id: str) -> None:
        with self._lock:
            self._items.pop(item_id, None)
