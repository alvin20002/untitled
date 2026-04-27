from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class UserSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role: str


class RoleUpdateRequest(BaseModel):
    role: str = Field(pattern="^(member|admin)$")
