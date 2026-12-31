from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    database: Literal["ok"] = "ok"
    database_latency_ms: float


class GoogleAuthRequest(BaseModel):
    credential: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    google_sub: str
    email: str
    name: str | None
    picture: str | None
    created_at: datetime
    last_login_at: datetime


class GoogleAuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    is_new_user: bool
    user: UserResponse
