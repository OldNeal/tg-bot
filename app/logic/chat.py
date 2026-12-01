from app.logic.base import BaseLogic
from app.logic.utils import class_decor


@class_decor
class ChatLogic(BaseLogic):
    async def chat_info(self):
        return await self.register_chat(self.chat, core_client=self.client, headers=self.headers)

    async def saved_chat_info(self):
        return await self.client.chat_telegram(tg_id=self.chat.id)

    async def delete_chat(self, chat_id: int):
        return await self.client.chat_delete(
            tg_id=self.chat.id, headers={'chat_id': str(chat_id)},
        )

    async def get_chat_info(self):
        return await self.fetch_chat(self.chat.id, chat=self.chat, headers=self.headers)

    async def chat_headers(self):
        return {'chat_id': str(await self.chat_id)}

    async def chat_settings(self):
        return await self.client.chat_settings(headers=await self.chat_headers())

    async def chat_settings_redact(self, data: dict):
        return await self.client.chat_settings_redact(
            self.schemas.QueryChatSetting(parametrs=data), headers=await self.chat_headers(),
        )

    async def chat_settings_default(self, parametr=None, is_all=False, group=None):
        return await self.client.chat_settings_default(
            self.schemas.QueryChatSettingDefault(to_default=self.schemas.ChatSettingDefault(
                parametr=parametr, group=group, is_all=is_all,
            )), headers=await self.chat_headers(),
        )
