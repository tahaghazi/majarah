"""
Versioned API routing. A future v2 gets its own module and mount point;
v1 stays untouched so existing clients keep working.
"""

from django.urls import include, path
from rest_framework.routers import SimpleRouter

from apps.contact.views import ContactRequestCreateView, ContactTokenView
from apps.projects.views import ProjectCategoryViewSet, ProjectViewSet
from apps.services.views import ServiceViewSet
from apps.testimonials.views import TestimonialViewSet

from . import views

router = SimpleRouter(trailing_slash=True)
router.register("services", ServiceViewSet, basename="service")
router.register("projects", ProjectViewSet, basename="project")
router.register("project-categories", ProjectCategoryViewSet, basename="project-category")
router.register("testimonials", TestimonialViewSet, basename="testimonial")

v1_patterns = [
    path("site/", views.SiteView.as_view(), name="site"),
    path("company/", views.AboutView.as_view(), name="company"),
    path("pages/home/", views.HomeView.as_view(), name="home"),
    path("sitemap/", views.SitemapView.as_view(), name="sitemap"),
    path("health/", views.HealthView.as_view(), name="health"),
    path("contact/token/", ContactTokenView.as_view(), name="contact-token"),
    path("contact/", ContactRequestCreateView.as_view(), name="contact"),
    path("", include(router.urls)),
]

urlpatterns = [
    path("v1/", include((v1_patterns, "v1"), namespace="v1")),
]
