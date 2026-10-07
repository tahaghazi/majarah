"""
Uniform error envelope for every API error:

    {"error": {"status": 400, "code": "invalid", "message": "...", "fields": {...}}}

The frontend relies on this shape to show field-level form errors.
"""

from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.utils.translation import gettext as _
from rest_framework import exceptions
from rest_framework.views import exception_handler


def _first_message(detail):
    if isinstance(detail, list) and detail:
        return _first_message(detail[0])
    if isinstance(detail, dict) and detail:
        return _first_message(next(iter(detail.values())))
    return str(detail)


def api_exception_handler(exc, context):
    if isinstance(exc, Http404):
        exc = exceptions.NotFound()
    elif isinstance(exc, PermissionDenied):
        exc = exceptions.PermissionDenied()

    response = exception_handler(exc, context)
    if response is None:
        return None

    detail = response.data
    payload = {"status": response.status_code, "code": getattr(exc, "default_code", "error")}

    if isinstance(exc, exceptions.ValidationError):
        payload["code"] = "validation_error"
        payload["message"] = _("Please correct the highlighted fields.")
        if isinstance(detail, dict):
            non_field = detail.pop("non_field_errors", None)
            payload["fields"] = {k: [str(m) for m in (v if isinstance(v, list) else [v])] for k, v in detail.items()}
            if non_field:
                payload["message"] = _first_message(non_field)
        else:
            payload["message"] = _first_message(detail)
    elif isinstance(exc, exceptions.Throttled):
        payload["code"] = "throttled"
        payload["message"] = _("Too many requests. Please try again later.")
        if exc.wait:
            payload["retry_after"] = int(exc.wait)
    else:
        payload["message"] = _first_message(detail)
        if isinstance(exc, exceptions.APIException) and hasattr(exc, "get_codes"):
            codes = exc.get_codes()
            if isinstance(codes, str):
                payload["code"] = codes

    response.data = {"error": payload}
    return response
