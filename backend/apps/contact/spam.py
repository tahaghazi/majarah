"""
Layered, privacy-friendly spam protection for the public contact form:

1. Form token — a signed timestamp the frontend fetches when the form is
   shown. Submissions without a valid token, submitted implausibly fast
   (< MIN_SECONDS) or long after (> MAX_AGE) are rejected/flagged.
2. Honeypot — a visually hidden ``website`` field that humans never fill.
3. Rate limiting — the ``contact`` DRF throttle scope (per IP).
4. Content heuristics — excessive links mark a submission as spam.

The architecture leaves room to plug in a CAPTCHA (e.g. Cloudflare Turnstile)
as another check in this module without touching the view or serializer.
"""

import re
import time

from django.core import signing

SALT = "contact-form-token"
MIN_SECONDS = 3
MAX_AGE = 60 * 60 * 6
MAX_LINKS = 3
_LINK_RE = re.compile(r"https?://|www\.", re.IGNORECASE)


def issue_token() -> str:
    return signing.dumps({"t": time.time()}, salt=SALT)


class TokenError(Exception):
    pass


def check_token(token: str) -> None:
    if not token:
        raise TokenError("missing")
    try:
        data = signing.loads(token, salt=SALT, max_age=MAX_AGE)
    except signing.SignatureExpired as exc:
        raise TokenError("expired") from exc
    except signing.BadSignature as exc:
        raise TokenError("invalid") from exc
    if time.time() - float(data.get("t", 0)) < MIN_SECONDS:
        raise TokenError("too_fast")


def looks_like_spam(*, honeypot: str, message: str) -> bool:
    if honeypot:
        return True
    return len(_LINK_RE.findall(message or "")) > MAX_LINKS
