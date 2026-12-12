from http import HTTPStatus

from app.core.schemas import AchievementProgress, BaseExceptionResponse, HTTPValidationError
from app.exception.base import CoreError
from app.logic.base import BaseLogic
from app.logic.utils import class_decor


async def achievement_collection(client) -> list[AchievementProgress]:
    result = await client.achievement_collection()
    if isinstance(result, BaseExceptionResponse):
        raise CoreError(result.message, status_code=result.status_code)
    if isinstance(result, HTTPValidationError):
        raise CoreError('Core отклонил запрос на просмотр достижений')
    return result.root


@class_decor
class AchievementLogic(BaseLogic):
    async def collection_page(self, page: int, show_all: bool, sort_progress: bool):
        result = await self.client.achievement_collection_pages(page=page, per_page=5, show_all=show_all, sort_progress=sort_progress)
        if isinstance(result, BaseExceptionResponse):
            raise CoreError(result.message, status_code=result.status_code)
        if isinstance(result, HTTPValidationError):
            raise CoreError('Core отклонил запрос на просмотр достижений')
        return result

    async def collection(self) -> list[AchievementProgress]:
        return await achievement_collection(self.client)

    async def card_levels(self, code: str) -> list[AchievementProgress]:
        result = await self.client.achievement_info(code=code)
        if isinstance(result, BaseExceptionResponse):
            if result.status_code == HTTPStatus.NOT_FOUND:
                return []
            raise CoreError(result.message, status_code=result.status_code)
        if isinstance(result, HTTPValidationError):
            raise CoreError('Core отклонил запрос на просмотр достижения')
        return result.root
