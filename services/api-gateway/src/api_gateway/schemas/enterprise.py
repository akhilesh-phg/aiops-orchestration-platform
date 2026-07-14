"""Enterprise API schemas."""

from pydantic import BaseModel


class ThemeUpdateRequest(BaseModel):
    primaryColor: str | None = None
    secondaryColor: str | None = None
    accentColor: str | None = None
    fontFamily: str | None = None
    logoUrl: str | None = None
    darkMode: bool | None = None
    customCSS: str | None = None


class ModuleToggleRequest(BaseModel):
    enabled: bool


class FineTuningJobRequest(BaseModel):
    base_model: str = "llama-3.1-8b"
    dataset_uri: str
    hyperparameters: dict | None = None


class SSOLoginRequest(BaseModel):
    redirect_uri: str = "http://localhost:3000/"
