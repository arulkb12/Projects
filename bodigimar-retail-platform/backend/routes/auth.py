# -*- coding: utf-8 -*-
from fastapi import APIRouter
from fastapi.responses import RedirectResponse

from config.settings import settings
from services.email_service import gmail_service

router = APIRouter(tags=["auth"])


@router.get("/auth/google")
async def google_auth():
    auth_url = gmail_service.get_authorization_url()
    return RedirectResponse(url=auth_url)


@router.get("/auth/callback")
async def auth_callback(code: str):
    tokens = gmail_service.exchange_code_for_tokens(code)
    return {
        "message": "Authentication successful. Refresh token saved.",
        "refresh_token_saved": bool(tokens.get("refresh_token")),
    }


@router.get("/auth/status")
async def auth_status():
    configured = bool(settings.GOOGLE_REFRESH_TOKEN and settings.GOOGLE_CLIENT_ID)
    return {
        "configured": configured,
        "sender": settings.GMAIL_SENDER if configured else None,
    }
