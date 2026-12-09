from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


class UserProfileBase(BaseModel):
    user_id: UUID
    display_name: str = Field(min_length=3)
    bio: str | None = None

    model_config = ConfigDict(
        from_attributes=True,
    )

class UserProfile(UserProfileBase):
    id: UUID

class UserProfileCreate(UserProfileBase): ...

class UserProfileResponse(UserProfileBase):
    id: UUID
