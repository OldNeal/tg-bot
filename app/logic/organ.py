from app.logic.base import BaseLogic
from app.logic.utils import class_decor
from app.validate.core import QueryOrganSetting, QueryOrganSettingDefault, OrganSettingDefault

@class_decor
class OrganLogic(BaseLogic):
    async def member(self, purpose_tg_id: int | None = None, *, user_id: int | None = None):
        if user_id is None:
            user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_member(user_id)

    async def search(self, value: str, page: int | None = None):
        return await self.client.organ_search(value, page=page)

    async def info(self, organ_id: int | None = None, purpose_tg_id: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_info(organ_id, user_id)

    async def info_members(self, organ_id: int | None = None, purpose_tg_id: int | None = None, page: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_info_members(organ_id, user_id, page=page)

    async def info_description(self, organ_id: int | None = None, purpose_tg_id: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_info_description(organ_id, user_id)
    
    async def list(self, page: int | None = None):
        return await self.client.organ_list(page=page)

    async def top_members(self):
        return await self.client.organ_top_members()
    
    async def top_days(self):
        return await self.client.organ_top_days()




    async def login(self, organ_id: int | None = None):
        return await self.client.organ_login(organ_id)

    async def exit(self):
        return await self.client.organ_exit()
    
    async def create(self, name: str):
        return await self.client.organ_create(name)

    async def settings(self):
        return await self.client.organ_settings_values()

    async def settings_detail(self):
        return await self.client.organ_settings()

    async def settings_redact(self, data: dict):
        query = QueryOrganSetting(parametrs=data)
        return await self.client.organ_settings_redact(query)

    async def settings_default(self, parametr: str | None = None, group: str | None = None, is_all: bool = False,):
        default = OrganSettingDefault(parametr=parametr, group=group, is_all=is_all)
        query = QueryOrganSettingDefault(to_default=default)
        return await self.client.organ_settings_default(query)

    async def capture(self):
        return await self.client.organ_capture()

    async def delete(self, organ_id: int):
        return await self.client.organ_delete(organ_id)




    async def uprank(self, purpose_tg_id: int | None = None, rank: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_uprank(user_id, rank)

    async def downrank(self, purpose_tg_id: int | None = None, rank: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_downrank(user_id, rank)

    async def kick(self, purpose_tg_id: int):
        user_id = await self.get_user_id(purpose_tg_id)
        return await self.client.organ_kick(user_id)
    
    async def titul_redact(self, purpose_tg_id: int | None = None, titul: str | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_titul_redact(user_id, titul)
    
    async def titul_delete(self, purpose_tg_id: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_titul_delete(user_id)
    
    async def give(self, purpose_tg_id: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.organ_give(user_id)
