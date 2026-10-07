from django.db import models
from django.utils.translation import gettext_lazy as _


class Icon(models.TextChoices):
    """
    Line icons available in the frontend icon set (frontend/app/components/ui/BrandIcon.vue).
    Adding an icon requires adding its SVG there first.
    """

    BUILDING = "building", _("Building")
    TOWER = "tower", _("High-rise")
    CRANE = "crane", _("Crane")
    BLUEPRINT = "blueprint", _("Blueprint / design")
    COMPASS = "compass", _("Compass / engineering")
    RULER = "ruler", _("Ruler / measurement")
    LAYERS = "layers", _("Layers / structure")
    ROAD = "road", _("Road / infrastructure")
    BRIDGE = "bridge", _("Bridge")
    HELMET = "helmet", _("Safety helmet")
    TOOLS = "tools", _("Tools / maintenance")
    BOLT = "bolt", _("Electrical")
    DROP = "drop", _("Plumbing / water")
    FAN = "fan", _("HVAC / mechanical")
    BRUSH = "brush", _("Finishing / interiors")
    HOME = "home", _("Residential")
    FACTORY = "factory", _("Industrial")
    SHIELD = "shield", _("Safety / quality")
    CLOCK = "clock", _("Timely delivery")
    USERS = "users", _("Team")
    CHECK = "check", _("Quality check")
    TARGET = "target", _("Precision")
    HANDSHAKE = "handshake", _("Partnership / trust")
    CHART = "chart", _("Project management")
    LEAF = "leaf", _("Sustainability")
    STAR = "star", _("Excellence")
