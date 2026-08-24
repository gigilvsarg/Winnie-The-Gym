import logging

from django.conf import settings
from django.db import connections
from django.http import JsonResponse

logger = logging.getLogger(__name__)


def _check_database():
    with connections['default'].cursor() as cursor:
        cursor.execute('SELECT 1')


def _check_redis():
    import redis

    redis_config = settings.CHANNEL_LAYERS['default']['CONFIG']['hosts'][0]
    if isinstance(redis_config, (tuple, list)):
        host, port = redis_config
    else:
        host, port = redis_config, 6379

    client = redis.Redis(
        host=host,
        port=port,
        socket_connect_timeout=2,
        socket_timeout=2,
    )
    try:
        client.ping()
    finally:
        client.close()


def _check_mongo():
    from pymongo import MongoClient

    client = MongoClient(
        settings.MONGODB['URI'],
        serverSelectionTimeoutMS=2000,
        connectTimeoutMS=2000,
        socketTimeoutMS=2000,
    )
    try:
        client.admin.command('ping')
    finally:
        client.close()


def _run_check(name, check):
    try:
        check()
    except Exception as exc:
        logger.error('Health check failed for %s: %s', name, exc, exc_info=True)
        result = {'status': 'error'}
        if settings.DEBUG:
            result['error'] = str(exc)
        return result
    return {'status': 'ok'}


def health(request):
    dependencies = {
        'postgres': _run_check('postgres', _check_database),
        'redis': _run_check('redis', _check_redis),
        'mongo': _run_check('mongo', _check_mongo),
    }
    is_healthy = all(
        dependency['status'] == 'ok'
        for dependency in dependencies.values()
    )
    response_status = 'ok' if is_healthy else 'degraded'

    return JsonResponse(
        {
            'status': response_status,
            'service': 'winnie-the-gym-api',
            'version': '0.1.0',
            'dependencies': dependencies,
        },
        status=200 if is_healthy else 503,
    )
