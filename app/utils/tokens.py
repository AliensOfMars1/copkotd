"""
Password reset token helpers.
Tokens are URL-safe random strings; stored plaintext in DB.
Short-lived (1 hour) + single-use, so plaintext storage is acceptable.
"""
import secrets
from datetime import datetime, timedelta


def generate_reset_token():
    """Return a URL-safe token (43 chars) and its expiry (1 hour from now)."""
    token = secrets.token_urlsafe(32)
    expires = datetime.utcnow() + timedelta(hours=1)
    return token, expires


def is_token_valid(user, token):
    """Check token matches and hasn't expired."""
    if not user or not user.reset_token:
        return False
    if user.reset_token != token:
        return False
    if user.reset_token_expires and user.reset_token_expires < datetime.utcnow():
        return False
    return True