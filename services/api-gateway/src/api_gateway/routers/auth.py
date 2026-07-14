"""Authentication endpoints — login, refresh, logout, current user."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Request

from api_gateway.config import settings
from api_gateway.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    MfaVerifyRequest,
    RefreshRequest,
    TokenResponse,
    UserResponse,
)
from api_gateway.services.auth import AuthService
from api_gateway.services.session import SessionService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

_auth = AuthService()
_sessions = SessionService()


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest) -> TokenResponse:
    try:
        tokens = await _auth.login(body.username, body.password)
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid credentials") from exc

    claims = await _auth.decode_token(tokens["access_token"])
    user = _auth.extract_user(claims)
    mfa_required = settings.mfa_enabled
    session_id = await _sessions.create_session(
        user_id=user["sub"],
        claims=user,
        access_token_ttl=tokens.get("expires_in"),
        mfa_pending=mfa_required,
    )

    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens.get("refresh_token"),
        expires_in=tokens.get("expires_in", 900),
        session_id=session_id,
        mfa_required=mfa_required,
    )


@router.post("/mfa/verify", response_model=TokenResponse)
async def verify_mfa(body: MfaVerifyRequest, request: Request) -> TokenResponse:
    session_id = request.headers.get("X-Session-ID")
    if not session_id:
        raise HTTPException(status_code=400, detail="X-Session-ID header required")

    session = await _sessions.get_session(session_id)
    if not session:
        raise HTTPException(status_code=401, detail="Session expired")

    if not session.get("mfa_pending"):
        raise HTTPException(status_code=400, detail="MFA not required for this session")

    if body.code.strip() != settings.mfa_dev_code:
        raise HTTPException(status_code=401, detail="Invalid verification code")

    await _sessions.clear_mfa_pending(session_id)

    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return TokenResponse(
            access_token=auth_header[7:],
            expires_in=settings.session_idle_timeout_seconds,
            session_id=session_id,
            mfa_required=False,
        )

    raise HTTPException(status_code=401, detail="Bearer token required")


@router.post("/forgot-password")
async def forgot_password(body: ForgotPasswordRequest) -> dict:
    """Trigger password reset — logs request; integrate Keycloak email action in production."""
    logger.info("Password reset requested for %s", body.email)
    return {
        "message": "If an account exists for this email, reset instructions have been sent.",
    }


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshRequest) -> TokenResponse:
    try:
        tokens = await _auth.refresh_token(body.refresh_token)
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc

    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens.get("refresh_token"),
        expires_in=tokens.get("expires_in", 900),
    )


@router.get("/me", response_model=UserResponse)
async def me(request: Request) -> UserResponse:
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return UserResponse(**user)


@router.post("/logout")
async def logout(request: Request, body: RefreshRequest | None = None) -> dict:
    user = getattr(request.state, "user", None)
    session_id = request.headers.get("X-Session-ID")

    if session_id and user:
        await _sessions.invalidate_session(session_id, user.get("sub"))

    if body and body.refresh_token:
        await _auth.logout(body.refresh_token)

    return {"status": "logged_out"}
