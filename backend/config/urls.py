from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.utils.translation import gettext_lazy as _
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.contact.views import download_attachment

admin.site.site_header = _("Al-Majarah Lines Contracting — Website administration")
admin.site.site_title = _("Al-Majarah admin")
admin.site.index_title = _("Manage website content")
admin.site.site_url = settings.SITE_URL

urlpatterns = [
    path(f"{settings.ADMIN_URL}contact/attachment/<int:pk>/", download_attachment, name="contact-attachment"),
    path(settings.ADMIN_URL, admin.site.urls),
    path("api/", include("apps.api.urls")),
]

if settings.API_DOCS_ENABLED:
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="api-docs"),
    ]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]

handler404 = "apps.core.handlers.not_found"
handler500 = "apps.core.handlers.server_error"
