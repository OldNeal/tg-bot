import asyncio

from app.exception.base import CoreError
from app.logic.achievement import achievement_collection
from app.logic.base import BaseLogic
from app.logic.utils import class_decor
from app.logic.llm_prompts import command_context

@class_decor
class MainLogic(BaseLogic):
    async def database_pings(self) -> tuple[int | None, int | None]:
        async def ping(endpoint):
            try:
                response = await asyncio.wait_for(endpoint(), timeout=6)
                return response.ping_ms
            except Exception:
                return None

        postgres, redis = await asyncio.gather(
            ping(self.core_client.ping_postgres),
            ping(self.core_client.ping_redis),
        )
        return postgres, redis

    async def command_help_llm(self, question: str):
        query = self.schemas.QueryLLMAsk(prompt=question, system=command_context(), max_tokens=1500)
        return await self.client.llm_ask_llm_ask_post(query)

    async def earned_achievement_choices(self) -> dict[str, str]:
        entries = await achievement_collection(self.client)
        return {entry.code: entry.name for entry in entries if entry.earned_at is not None}

    async def settings_metadata(self):
        return await self.client.settings_metadata()

    async def user_settings(self):
        return await self.client.user_settings()

    async def user_settings_values(self):
        return await self.client.user_settings_values()

    async def user_settings_redact(self, data: dict):
        query = self.schemas.QueryUserSetting(parametrs=data)
        return await self.client.user_settings_redact(query)

    async def user_settings_default(self, parametr: str | None = None, is_all: bool = False, group: str | None = None):
        default = self.schemas.UserSettingDefault(parametr=parametr, group=group, is_all=is_all)
        query = self.schemas.QueryUserSettingDefault(to_default=default)
        return await self.client.user_settings_default(query)

    async def users_list(self, page: int | None = None, per_page: int | None = None):
        return await self.client.user_list(page=page, per_page=per_page)
    
    async def user_delete(self, user_id: int):
        return await self.client.user_delete(user_id, headers=self.admin_headers())

    async def user_info(self, user_id: int):
        return await self.client.get_info(headers={'user_id': str(user_id)})

    async def unlink_discord(self):
        result = await self.client.account_link_unlink()
        if isinstance(result, self.schemas.HTTPValidationError):
            raise CoreError('Core отклонил запрос на отвязку Discord')
        return result

    async def beyonder_sistem_info(self):
        return await self.client.beyonder_sistem_info()
