import imaplib
import email
from email.utils import parsedate_to_datetime
from typing import Optional
from datetime import datetime


class IMAPClient:
    def __init__(self, host: str, port: int, username: str, password: str, use_ssl: bool = True):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_ssl = use_ssl
        self.connection = None

    def connect(self):
        if self.use_ssl:
            self.connection = imaplib.IMAP4_SSL(self.host, self.port)
        else:
            self.connection = imaplib.IMAP4(self.host, self.port)
        self.connection.login(self.username, self.password)
        self.connection.select("INBOX")
        return self.connection

    def disconnect(self):
        if self.connection:
            try:
                self.connection.logout()
            except Exception:
                pass

    def fetch_emails(self, max_results: int = 50) -> list[dict]:
        if not self.connection:
            self.connect()
        results = []
        _, message_ids = self.connection.search(None, "ALL")
        ids = message_ids[0].split()[-max_results:] if message_ids[0] else []
        for uid in ids:
            _, msg_data = self.connection.fetch(uid, "(RFC822)")
            if msg_data and msg_data[0]:
                raw_email = msg_data[0][1]
                parsed = self._parse_imap_message(raw_email, uid.decode())
                results.append(parsed)
        return results

    def fetch_unseen(self, max_results: int = 50) -> list[dict]:
        if not self.connection:
            self.connect()
        results = []
        _, message_ids = self.connection.search(None, "UNSEEN")
        ids = message_ids[0].split()[-max_results:] if message_ids[0] else []
        for uid in ids:
            _, msg_data = self.connection.fetch(uid, "(RFC822)")
            if msg_data and msg_data[0]:
                raw_email = msg_data[0][1]
                parsed = self._parse_imap_message(raw_email, uid.decode())
                results.append(parsed)
        return results

    def _parse_imap_message(self, raw_email: bytes, uid: str) -> dict:
        msg = email.message_from_bytes(raw_email)
        subject = msg.get("Subject", "")
        sender = msg.get("From", "")
        recipients = msg.get("To", "")
        date_str = msg.get("Date", "")
        received_at = self._parse_date(date_str)

        body_text = ""
        body_html = ""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    try:
                        body_text = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                    except Exception:
                        pass
                elif content_type == "text/html":
                    try:
                        body_html = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                    except Exception:
                        pass
        else:
            try:
                body_text = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
            except Exception:
                pass

        return {
            "message_id": uid,
            "subject": subject,
            "sender": sender,
            "recipients": recipients,
            "body_text": body_text,
            "body_html": body_html,
            "received_at": received_at.isoformat() if received_at else None,
            "raw_data": raw_email.decode("utf-8", errors="ignore"),
        }

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        try:
            return parsedate_to_datetime(date_str)
        except Exception:
            return None
