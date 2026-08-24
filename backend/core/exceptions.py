import logging

from django.conf import settings
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    request = context.get('request')
    method = request.method if request else 'UNKNOWN'
    path = request.path if request else 'UNKNOWN'

    if response is None:
        logger.error(
            'Unhandled exception for %s %s',
            method,
            path,
            exc_info=True,
        )
        if settings.DEBUG:
            return None
        return Response(
            {'detail': 'Internal server error.'},
            status=500,
        )

    status_code = response.status_code
    log_method = logger.error if status_code >= 500 else logger.warning
    log_method(
        'API exception for %s %s with status %s',
        method,
        path,
        status_code,
        exc_info=status_code >= 500,
    )
    return response
