from rest_framework.views import exception_handler
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF to standardise errors into a clean, predictable format.
    """
    response = exception_handler(exc, context)

    if response is not None:
        custom_data = {
            'status': 'error',
            'message': 'An error occurred during request processing.',
            'errors': response.data
        }
        
        # Pull detail message if available
        if isinstance(response.data, dict):
            if 'detail' in response.data:
                custom_data['message'] = response.data['detail']
            elif 'non_field_errors' in response.data:
                custom_data['message'] = response.data['non_field_errors'][0]

        response.data = custom_data
    else:
        # Standard server errors (500)
        logger.error(f"Unhandled Exception: {exc}", exc_info=True)
        
    return response
