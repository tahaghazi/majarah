import logging

from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse

from .models import ContactRequest

logger = logging.getLogger(__name__)


def notify_staff(request_obj: ContactRequest, admin_base_url: str = "") -> None:
    """Email the office about a new enquiry. Failure never breaks the submission."""
    recipients = settings.CONTACT_NOTIFY_EMAILS
    if not recipients or request_obj.status == ContactRequest.Status.SPAM:
        return
    admin_path = reverse("admin:contact_contactrequest_change", args=[request_obj.pk])
    lines = [
        f"Type: {request_obj.get_kind_display()}",
        f"Name: {request_obj.name}",
        f"Phone: {request_obj.phone}",
        f"Email: {request_obj.email or '-'}",
        f"Company: {request_obj.company or '-'}",
        f"Service: {request_obj.service or '-'}",
        f"Attachment: {'yes' if request_obj.attachment else 'no'}",
        "",
        request_obj.message,
        "",
        f"Open in admin: {admin_base_url}{admin_path}",
    ]
    try:
        send_mail(
            subject=f"[Website] New {request_obj.get_kind_display().lower()} from {request_obj.name}",
            message="\n".join(lines),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipients,
            fail_silently=False,
        )
    except Exception:  # pragma: no cover - depends on mail server
        logger.exception("Failed to send contact notification for request %s", request_obj.pk)
