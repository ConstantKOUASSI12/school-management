from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(frozen=True)
class School:
    name: str
    id: str = field(default_factory=lambda: str(uuid4()))

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name}
