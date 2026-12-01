from __future__ import annotations

import hashlib
import json
import os
import smtplib
import ssl
from email.message import EmailMessage
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


RESEND_EMAILS_URL = "https://api.resend.com/emails"


def _common_config() -> tuple[str, str]:
    sender = (os.getenv("EMAIL_FROM_EMAIL") or os.getenv("SMTP_FROM_EMAIL") or "").strip()
    app_url = os.getenv("PUBLIC_APP_URL", "").strip().rstrip("/")
    if not sender or not app_url:
        raise RuntimeError("EMAIL_FROM_EMAIL (or SMTP_FROM_EMAIL) and PUBLIC_APP_URL are required.")
    parsed = urlsplit(app_url)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname or parsed.username or parsed.password:
        raise RuntimeError("PUBLIC_APP_URL must be a valid absolute HTTP(S) origin.")
    if os.getenv("APP_ENV", "development").lower() in {"staging", "production"} and parsed.scheme != "https":
        raise RuntimeError("PUBLIC_APP_URL must use HTTPS in staging/production.")
    if parsed.query or parsed.fragment:
        raise RuntimeError("PUBLIC_APP_URL must not contain a query string or fragment.")
    return sender, app_url


def _required_config() -> tuple[str, int, str, str, str, bool, bool, str]:
    host = os.getenv("SMTP_HOST", "").strip()
    sender, app_url = _common_config()
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_PASSWORD", "")
    port = int(os.getenv("SMTP_PORT", "587"))
    use_ssl = os.getenv("SMTP_USE_SSL", "false").lower() in {"1", "true", "yes"}
    starttls = os.getenv("SMTP_STARTTLS", "true").lower() in {"1", "true", "yes"}
    if not host:
        raise RuntimeError("SMTP_HOST is required when EMAIL_PROVIDER=smtp.")
    if bool(username) != bool(password):
        raise RuntimeError("SMTP_USERNAME and SMTP_PASSWORD must be configured together.")
    if not use_ssl and not starttls:
        raise RuntimeError("SMTP must use implicit TLS or STARTTLS.")
    return host, port, sender, username, password, use_ssl, starttls, app_url


def _required_resend_config() -> tuple[str, str, str]:
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    sender, app_url = _common_config()
    if not api_key:
        raise RuntimeError("RESEND_API_KEY is required when EMAIL_PROVIDER=resend.")
    return api_key, sender, app_url


def _provider() -> str:
    provider = os.getenv("EMAIL_PROVIDER", "smtp").strip().lower()
    if provider not in {"smtp", "resend"}:
        raise RuntimeError("EMAIL_PROVIDER must be 'smtp' or 'resend'.")
    return provider


def is_email_configured() -> bool:
    try:
        if _provider() == "resend":
            _required_resend_config()
        else:
            _required_config()
        return True
    except (RuntimeError, ValueError):
        return False


def _message_content(*, recipient: str, display_name: str, token: str, app_url: str) -> tuple[str, str]:
    reset_url = f"{app_url}/#reset?token={token}"
    name = display_name.strip() or "there"
    subject = "Reset your A30 AI Executive password"
    body = (
        f"Hello {name},\n\n"
        "We received a request to reset your A30 AI Executive password. "
        "Use the secure link below within 30 minutes. It can only be used once.\n\n"
        f"{reset_url}\n\n"
        "If you did not request this, you can ignore this email. Your password will not change.\n"
    )
    return subject, body


def _send_resend_email(*, recipient: str, display_name: str, token: str) -> None:
    api_key, sender, app_url = _required_resend_config()
    subject, body = _message_content(recipient=recipient, display_name=display_name, token=token, app_url=app_url)
    request_body = json.dumps(
        {"from": sender, "to": [recipient], "subject": subject, "text": body},
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    idempotency_key = hashlib.sha256(token.encode("utf-8")).hexdigest()
    request = Request(
        RESEND_EMAILS_URL,
        data=request_body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Idempotency-Key": idempotency_key,
        },
    )
    try:
        with urlopen(request, timeout=10) as response:
            status = int(getattr(response, "status", 200))
            if not 200 <= status < 300:
                raise RuntimeError(f"Resend API returned HTTP {status}.")
    except HTTPError as exc:
        # Never include the provider response body: it may contain user data or diagnostic secrets.
        raise RuntimeError(f"Resend API returned HTTP {exc.code}.") from None
    except URLError:
        raise RuntimeError("Resend API connection failed.") from None


def send_password_reset_email(*, recipient: str, display_name: str, token: str) -> None:
    if _provider() == "resend":
        _send_resend_email(recipient=recipient, display_name=display_name, token=token)
        return

    host, port, sender, username, password, use_ssl, starttls, app_url = _required_config()
    subject, body = _message_content(recipient=recipient, display_name=display_name, token=token, app_url=app_url)
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(body)

    context = ssl.create_default_context()
    if use_ssl:
        with smtplib.SMTP_SSL(host, port, timeout=10, context=context) as smtp:
            if username:
                smtp.login(username, password)
            smtp.send_message(message)
        return

    with smtplib.SMTP(host, port, timeout=10) as smtp:
        smtp.ehlo()
        if starttls:
            smtp.starttls(context=context)
            smtp.ehlo()
        if username:
            smtp.login(username, password)
        smtp.send_message(message)
