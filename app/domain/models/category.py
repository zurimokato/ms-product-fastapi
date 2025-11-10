from dataclasses import dataclass
from sqlalchemy import DateTime
@dataclass(slots=True)
class Category:
    id: int | None
    name: str
    description: str | None = None
    created_at: DateTime | None = None
    updated_at: DateTime | None = None