from collections.abc import Awaitable, Callable
from time import perf_counter
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.logging.base import botlog


class FeatureTimingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        started = perf_counter()
        try:
            return await handler(event, data)
        finally:
            botlog.logger.debug(
                'Обработано событие модуля',
                event_type=type(event).__name__,
                elapsed_ms=round((perf_counter() - started) * 1000, 2),
            )
