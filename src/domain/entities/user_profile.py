from dataclasses import dataclass
from uuid import UUID


@dataclass
class UserProfile:
    id: UUID
    user_id: UUID
    display_name: str
    bio: str | None