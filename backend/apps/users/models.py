from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Project-owned user model, created up-front so customer accounts, staff
    roles or SSO can be added later without a painful auth-model migration.
    """

    class Meta(AbstractUser.Meta):
        swappable = "AUTH_USER_MODEL"
