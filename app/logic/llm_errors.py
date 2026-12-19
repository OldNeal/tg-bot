"""Распознавание ответа Core об исчерпанном лимите ИИ."""
from clientele.api.exceptions import APIException

from app.exception.base import CoreError


def is_llm_daily_limit(error: Exception) -> bool:
    if isinstance(error, CoreError):
        return error.code == 421
    if isinstance(error, APIException):
        return error.response.status_code == 421
    return False
