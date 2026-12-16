from app.models.school import School
from app.repositories.base import InMemoryRepository


class SchoolRepository(InMemoryRepository[School]):
    pass
