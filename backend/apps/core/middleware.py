from django.conf import settings
from django.utils import translation

_SUPPORTED = {code for code, _name in settings.LANGUAGES}


class QueryLanguageMiddleware:
    """
    Let API clients select the content language with ``?lang=ar|en``.

    An explicit query parameter is preferable to Accept-Language for an API:
    responses become cacheable by URL alone, and the Nuxt server can request a
    specific locale regardless of the visitor's browser headers.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lang = request.GET.get("lang")
        if lang in _SUPPORTED:
            translation.activate(lang)
            request.LANGUAGE_CODE = lang
        return self.get_response(request)
