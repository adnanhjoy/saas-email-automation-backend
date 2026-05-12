from integrations.email_sender import send_email, render_template
from core.config import settings


class NotificationService:
    async def send_otp_email(self, to_email: str, otp: str):
        html = render_template("otp_email", otp=otp)
        await send_email(
            to_email=to_email,
            subject="Your OTP Code",
            html_body=html,
            text_body=f"Your OTP code is: {otp}",
        )

    async def send_join_session_email(
        self,
        to_email: str,
        tour_name: str,
        location: str,
        travel_date: str,
        join_link: str,
    ):
        html = render_template(
            "join_session",
            tour_name=tour_name,
            location=location,
            travel_date=travel_date,
            join_link=join_link,
        )
        await send_email(
            to_email=to_email,
            subject=f"You're invited to {tour_name}",
            html_body=html,
            text_body=f"Join {tour_name} at {join_link}",
        )

    async def send_subscription_alert(self, to_email: str, message: str):
        html = render_template("subscription_alert", message=message)
        await send_email(
            to_email=to_email,
            subject="Subscription Update",
            html_body=html,
            text_body=message,
        )
