
import os
import smtplib
import ssl

from datetime import date
from email.message import EmailMessage
from email.utils import parseaddr

from dotenv import load_dotenv


load_dotenv()


def create_welcome_email(
    employee_name: str,
    recipient_email: str,
    designation: str,
    joining_date: date,
    hr_contact_name: str = "HR Team",
) -> dict:
    """Create a welcome email draft for a new employee."""

    if not employee_name.strip():
        raise ValueError("Employee name is required.")

    if not designation.strip():
        raise ValueError("Designation is required.")

    if parseaddr(recipient_email)[1] != recipient_email:
        raise ValueError("A valid recipient email address is required.")

    if "@" not in recipient_email:
        raise ValueError("A valid recipient email address is required.")

    subject = f"Welcome to the Team, {employee_name}!"

    body = f"""Hi {employee_name},

Welcome to the team!

We are pleased to have you join us as a {designation}.

Your joining date is {joining_date.strftime("%d %B %Y")}.

Our team will share the necessary onboarding details and help you
get started with the organization.

If you have any questions, please feel free to contact {hr_contact_name}.

We look forward to working with you!

Best regards,
{hr_contact_name}
Human Resources
"""

    return {
        "to": recipient_email,
        "subject": subject,
        "body": body,
        "status": "Draft",
    }


def send_email(
    email_draft: dict,
    approved: bool = False,
) -> dict:
    """Send an email only after explicit approval."""

    if approved is not True:
        raise ValueError(
            "Email sending requires explicit approval."
        )

    required_fields = {"to", "subject", "body"}

    if not required_fields.issubset(email_draft):
        raise ValueError("Email draft is missing required fields.")

    sender_email = os.getenv("SMTP_EMAIL")
    app_password = os.getenv("SMTP_APP_PASSWORD")

    if not sender_email or not app_password:
        raise ValueError(
            "SMTP credentials are not configured in the .env file."
        )

    recipient_email = email_draft["to"]

    if (
        not isinstance(recipient_email, str)
        or parseaddr(recipient_email)[1] != recipient_email
        or "@" not in recipient_email
    ):
        raise ValueError("Invalid recipient email address.")

    message = EmailMessage()
    message["From"] = sender_email
    message["To"] = recipient_email
    message["Subject"] = email_draft["subject"]
    message.set_content(email_draft["body"])

    try:
        context = ssl.create_default_context()

        with smtplib.SMTP(
            "smtp.gmail.com",
            587,
            timeout=30,
        ) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(sender_email, app_password)
            server.send_message(message)

        return {
            "status": "Sent",
            "message": "Email sent successfully.",
            "recipient": recipient_email,
        }

    except (smtplib.SMTPException, OSError) as error:
        raise RuntimeError(
            f"Unable to send email: {error}"
        ) from error
