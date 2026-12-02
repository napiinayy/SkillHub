from django.conf import settings


class InstanceHeaderMiddleware:
    """Add an X-Served-By-Instance header so curl can show which server answered."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if settings.INSTANCE_ID:
            response["X-Served-By-Instance"] = settings.INSTANCE_ID
        return response
