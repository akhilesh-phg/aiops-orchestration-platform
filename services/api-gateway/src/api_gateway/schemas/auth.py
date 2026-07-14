from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    expires_in: int
    token_type: str = "Bearer"
    session_id: str | None = None
    mfa_required: bool = False


class RefreshRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    refresh_token: str


class MfaVerifyRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    code: str = Field(min_length=4, max_length=12)


class ForgotPasswordRequest(BaseModel):
    model_config = ConfigDict(strict=True)

    email: str = Field(min_length=3)


class UserResponse(BaseModel):
    sub: str
    email: str | None = None
    name: str | None = None
    roles: list[str] = Field(default_factory=list)
