import json
import base64
from typing import Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timezone

from core.config import settings


def build_gmail_service(token_json: str):
    creds_dict = json.loads(token_json)
    creds = Credentials.from_authorized_user_info(creds_dict)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_json = creds.to_json()
    elif not creds or not creds.valid:
        raise ValueError("Invalid Gmail credentials")
    service = build("gmail", "v1", credentials=creds)
    return service, token_json


async def fetch_emails_from_gmail(token_json: str, max_results: int = 50) -> list[dict]:
    service, updated_token = build_gmail_service(token_json)
    results = []
    try:
        response = service.users().messages().list(
            userId="me", maxResults=max_results, q="after:2024/01/01"
        ).execute()
        messages = response.get("messages", [])
        for msg_data in messages:
            msg = service.users().messages().get(
                userId="me", id=msg_data["id"], format="full"
            ).execute()
            parsed = _parse_gmail_message(msg)
            results.append(parsed)
    except HttpError as e:
        print(f"Gmail API error: {e}")
    return results


def _parse_gmail_message(msg: dict) -> dict:
    headers = {h["name"]: h["value"] for h in msg["payload"].get("headers", [])}
    subject = headers.get("Subject", "")
    sender = headers.get("From", "")
    recipients = headers.get("To", "")
    received_at_str = headers.get("Date", "")
    received_at = _parse_email_date(received_at_str)

    body_text = ""
    body_html = ""
    if "parts" in msg["payload"]:
        for part in msg["payload"]["parts"]:
            mime = part.get("mimeType", "")
            if part.get("body", {}).get("data"):
                data = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="ignore")
                if mime == "text/plain":
                    body_text = data
                elif mime == "text/html":
                    body_html = data
    elif msg["payload"].get("body", {}).get("data"):
        data = base64.urlsafe_b64decode(msg["payload"]["body"]["data"]).decode("utf-8", errors="ignore")
        body_text = data

    return {
        "message_id": msg["id"],
        "subject": subject,
        "sender": sender,
        "recipients": recipients,
        "body_text": body_text,
        "body_html": body_html,
        "received_at": received_at.isoformat() if received_at else None,
        "raw_data": json.dumps(msg),
    }


def _parse_email_date(date_str: str) -> Optional[datetime]:
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(date_str)
    except Exception:
        return None


def get_gmail_auth_url() -> str:
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
            }
        },
        scopes=["https://www.googleapis.com/auth/gmail.readonly"],
        redirect_uri=settings.GOOGLE_REDIRECT_URI,
    )
    auth_url, _ = flow.authorization_url(prompt="consent", access_type="offline", include_granted_scopes="true")
    return auth_url


async def exchange_gmail_code(code: str) -> str:
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
            }
        },
        scopes=["https://www.googleapis.com/auth/gmail.readonly"],
        redirect_uri=settings.GOOGLE_REDIRECT_URI,
    )
    flow.fetch_token(code=code)
    return flow.credentials.to_json()
