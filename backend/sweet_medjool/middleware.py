import logging
import time
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class AuditLogMiddleware(MiddlewareMixin):
    """Logs incoming requests for audit and debugging."""

    def process_request(self, request):
        request.start_time = time.time()

    def process_response(self, request, response):
        if not hasattr(request, 'start_time'):
            return response

        duration = time.time() - request.start_time
        ip = request.META.get('REMOTE_ADDR')
        user = request.user if hasattr(request, 'user') and request.user.is_authenticated else 'Anonymous'

        logger.info(
            f"User: {user} | IP: {ip} | Method: {request.method} | "
            f"Path: {request.path} | Status: {response.status_code} | "
            f"Duration: {duration:.4f}s"
        )
        return response


class RateLimitMiddleware(MiddlewareMixin):
    """
    Placeholder Rate Limiting Middleware.
    Detailed rate limiting is configured at the API/DRF layer via AnonRateThrottle and UserRateThrottle.
    """

    def process_request(self, request):
        # In a real environment, you might integrate Redis rate-limiting here for absolute request validation
        pass
