import ipaddress

from django.conf import settings


def client_ip(request) -> str | None:
    """
    Best-effort client IP that only trusts X-Forwarded-For entries appended by
    our own reverse proxies (NUM_PROXIES), mirroring DRF's throttling logic.
    """
    num_proxies = settings.REST_FRAMEWORK.get("NUM_PROXIES") or 0
    candidate = request.META.get("REMOTE_ADDR", "")
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if num_proxies and forwarded:
        addrs = [a.strip() for a in forwarded.split(",") if a.strip()]
        if addrs:
            candidate = addrs[-min(num_proxies, len(addrs))]
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None
