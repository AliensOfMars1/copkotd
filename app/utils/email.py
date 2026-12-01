"""
Email sending helper — gracefully handles SMTP not being configured.

Behavior:
- If MAIL_USERNAME and MAIL_PASSWORD are set → sends real email via SMTP
- Otherwise → logs the email body to console (useful for local dev)
"""
import os
from flask import current_app, url_for
from flask_mail import Message
from app.extensions import mail


def _is_smtp_configured():
    return bool(
        os.getenv("MAIL_USERNAME") and os.getenv("MAIL_PASSWORD")
    )


def send_password_reset_email(user, token):
    """Send password reset link to the user's email."""
    reset_url = url_for("auth.reset_password", token=token, _external=True)

    subject = "Reset your Church of Pentecost Kwabenya Old Town English staff password"
    body = f"""Hello {user.first_name},

You requested a password reset for your staff account on
The Church of Pentecost Kwabenya Old Town English staff portal.

Click the link below to set a new password:

{reset_url}

This link expires in 1 hour. If you didn't request this reset, you can
safely ignore this email, your password remains unchanged.

God bless,
Kwabenya English Tech Team.
"""

    if not _is_smtp_configured():
        print("\n" + "=" * 60)
        print("[EMAIL] SMTP not configured — logging reset link instead")
        print(f"To: {user.email}")
        print(f"Subject: {subject}")
        print(f"Reset URL: {reset_url}")
        print("=" * 60 + "\n")
        return True

    try:
        msg = Message(
            subject=subject,
            recipients=[user.email],
            body=body,
        )
        mail.send(msg)
        return True
    except Exception as e:
        current_app.logger.exception("Email send failed")
        print(f"[EMAIL] Failed to send to {user.email}: {e}")
        print(f"Reset URL was: {reset_url}")
        return False