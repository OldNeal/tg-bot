import inspect
from functools import wraps
from httpx2 import ConnectError, TimeoutException, HTTPError, HTTPStatusError
from clientele.api.exceptions import APIException

from app.exception.base import CoreError, CoreTimeoutError
from app.validate.core import BaseExceptionResponse, HTTPValidationError


def _check_core_response(result):
    if isinstance(result, BaseExceptionResponse):
        raise CoreError(result.message, status_code=result.status_code)
    if isinstance(result, HTTPValidationError):
        message = '\n'.join(error.msg for error in result.detail)
        raise CoreError(message or 'Ошибка проверки данных в Core', status_code=422)
    return result


def _api_error(error):
    response = error.response
    message = 'Не удалось обработать ответ Core'
    try:
        body = response.json()
        if isinstance(body, dict) and isinstance(body.get('message'), str):
            message = body['message']
    except (ValueError, UnicodeDecodeError):
        pass
    return CoreError(message, status_code=response.status_code, reason=error.reason)

def class_decor(cls):
    for name, method in cls.__dict__.items():
        if isinstance(method, classmethod):
            setattr(cls, name, classmethod(core_error_decor(method.__func__)))
        elif isinstance(method, staticmethod):
            setattr(cls, name, staticmethod(core_error_decor(method.__func__)))
        elif callable(method):
            setattr(cls, name, core_error_decor(method))
    return cls

def core_error_decor(func):
    is_async = inspect.iscoroutinefunction(func)
    if is_async:
        @wraps(func)
        async def async_wrapped(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)
                return _check_core_response(result)
            except (ConnectError, TimeoutException) as error:
                raise CoreTimeoutError('Не удалось связаться с Core') from error
            except HTTPStatusError as error:
                raise CoreError('Core вернул ошибку HTTP', status_code=error.response.status_code) from error
            except APIException as error:
                raise _api_error(error) from error
            except HTTPError as error:
                raise CoreError('Ошибка HTTP при обращении к Core') from error
        return async_wrapped
    else:
        @wraps(func)
        def sync_wrapped(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                return _check_core_response(result)
            except (ConnectError, TimeoutException) as error:
                raise CoreTimeoutError('Не удалось связаться с Core') from error
            except HTTPStatusError as error:
                raise CoreError('Core вернул ошибку HTTP', status_code=error.response.status_code) from error
            except APIException as error:
                raise _api_error(error) from error
            except HTTPError as error:
                raise CoreError('Ошибка HTTP при обращении к Core') from error
        return sync_wrapped


