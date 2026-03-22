# -*- coding: utf-8 -*-
import base64
import logging
import os
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

from config.settings import settings

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


class GmailOAuthService:
    def get_authorization_url(self) -> str:
        flow = Flow.from_client_config(
            client_config={
                "web": {
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES,
        )
        flow.redirect_uri = settings.GOOGLE_REDIRECT_URI
        auth_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
        )
        return auth_url

    def exchange_code_for_tokens(self, code: str) -> dict:
        flow = Flow.from_client_config(
            client_config={
                "web": {
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES,
        )
        flow.redirect_uri = settings.GOOGLE_REDIRECT_URI
        flow.fetch_token(code=code)
        credentials = flow.credentials

        refresh_token = credentials.refresh_token
        if refresh_token:
            self._write_refresh_token_to_env(refresh_token)
            logger.info("[Gmail] Refresh token saved to .env file.")

        return {
            "access_token": credentials.token,
            "refresh_token": refresh_token,
            "token_uri": credentials.token_uri,
            "client_id": credentials.client_id,
            "client_secret": credentials.client_secret,
        }

    def send_email(self, subject: str, body: str, recipient: str) -> bool:
        credentials = self._get_credentials()
        service = build("gmail", "v1", credentials=credentials)

        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = settings.GMAIL_SENDER
        message["To"] = recipient

        text_part = MIMEText(body, "plain", "utf-8")
        message.attach(text_part)

        raw_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("utf-8")

        service.users().messages().send(
            userId="me",
            body={"raw": raw_message},
        ).execute()

        logger.info(f"[Gmail] Email sent to {recipient}: {subject}")
        return True

    def _get_credentials(self) -> Credentials:
        credentials = Credentials(
            token=None,
            refresh_token=settings.GOOGLE_REFRESH_TOKEN,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.GOOGLE_CLIENT_ID,
            client_secret=settings.GOOGLE_CLIENT_SECRET,
            scopes=SCOPES,
        )
        if not credentials.valid:
            credentials.refresh(Request())
        return credentials

    def _write_refresh_token_to_env(self, refresh_token: str) -> None:
        env_path = ".env"
        if not os.path.exists(env_path):
            with open(env_path, "w", encoding="utf-8") as f:
                f.write(f"GOOGLE_REFRESH_TOKEN={refresh_token}\n")
            return

        with open(env_path, "r", encoding="utf-8") as f:
            content = f.read()

        if "GOOGLE_REFRESH_TOKEN=" in content:
            content = re.sub(
                r"GOOGLE_REFRESH_TOKEN=.*",
                f"GOOGLE_REFRESH_TOKEN={refresh_token}",
                content,
            )
        else:
            content += f"\nGOOGLE_REFRESH_TOKEN={refresh_token}\n"

        with open(env_path, "w", encoding="utf-8") as f:
            f.write(content)


gmail_service = GmailOAuthService()
