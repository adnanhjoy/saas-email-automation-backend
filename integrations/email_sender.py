import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from core.config import settings


async def send_email(
    to_email: str,
    subject: str,
    html_body: str,
    text_body: str | None = None,
):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.FROM_EMAIL
    msg["To"] = to_email

    if text_body:
        msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)


def render_template(template_name: str, **kwargs) -> str:
    templates = {
        "otp_email": f"""
        <html><body style="font-family:Arial,sans-serif;padding:20px;">
        <h2>Your OTP Code</h2>
        <p>Your one-time password is: <strong>{kwargs.get('otp', '')}</strong></p>
        <p>This code expires in 10 minutes.</p>
        <p>If you did not request this, please ignore this email.</p>
        </body></html>
        """,
        "join_session": f"""
        <html><body style="font-family:Arial,sans-serif;padding:20px;">
        <h2>You're Invited!</h2>
        <p>You have been invited to join the tour session: <strong>{kwargs.get('tour_name', '')}</strong></p>
        <p>Location: {kwargs.get('location', 'N/A')}</p>
        <p>Travel Date: {kwargs.get('travel_date', 'N/A')}</p>
        <p>Click the link below to join without signing up:</p>
        <a href="{kwargs.get('join_link', '#')}" style="background:#007bff;color:white;padding:10px 20px;text-decoration:none;border-radius:5px;">Join Session</a>
        </body></html>
        """,
        "subscription_alert": f"""
        <html><body style="font-family:Arial,sans-serif;padding:20px;">
        <h2>Subscription Update</h2>
        <p>{kwargs.get('message', '')}</p>
        </body></html>
        """,
    }
    return templates.get(template_name, "<html><body>No template</body></html>")
