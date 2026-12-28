from __future__ import annotations

from app.core import schemas
from app.exception.base import CoreError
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

    async def warehouses(self):
        return await self.client.warehouse_list()

    async def warehouse_items(self, warehouse_id: int, page: int):
        if not warehouse_id:
            return await self.client.item_inventory(page=page, per_page=8)
        return await self.client.warehouse_contents(warehouse_id=warehouse_id, page=page, per_page=8)

    async def inventory_item(self, item_id: int):
        return await self.client.item_inventory_info(id=item_id)

    async def warehouse_create(self, name: str):
        return await self.client.warehouse_create(data=schemas.WarehouseName(name=name))

    async def warehouse_rename(self, warehouse_id: int, name: str):
        return await self.client.warehouse_rename(warehouse_id=warehouse_id, data=schemas.WarehouseName(name=name))

    async def warehouse_delete(self, warehouse_id: int):
        return await self.client.warehouse_delete(warehouse_id=warehouse_id)

    async def warehouse_transfer(self, transfer: schemas.WarehouseTransfer):
        return await self.client.warehouse_transfer(data=transfer)

    async def warehouse_settings(self, warehouse_id: int):
        return await self.client.warehouse_settings_values(warehouse_id=warehouse_id)

    async def warehouse_settings_detail(self, warehouse_id: int):
        return await self.client.warehouse_settings(warehouse_id=warehouse_id)

    async def warehouse_edit(self, warehouse_id: int, values: dict):
        return await self.client.warehouse_settings_redact(
            warehouse_id=warehouse_id, data=schemas.QueryOrganSetting(parametrs=values),
        )

    async def warehouse_reset(self, warehouse_id: int):
        default = schemas.WarehouseSettingDefault(parametr=None, group=None, is_all=True)
        return await self.client.warehouse_settings_default(
            warehouse_id=warehouse_id, data=schemas.QueryWarehouseSettingDefault(to_default=default),
        )

    async def warehouse_access(self, warehouse_id: int, user_id: int):
        return await self.client.warehouse_access_get(warehouse_id=warehouse_id, member_user_id=user_id)

    async def warehouse_access_edit(self, warehouse_id: int, user_id: int, values: dict):
        return await self.client.warehouse_access_replace(
            warehouse_id=warehouse_id, member_user_id=user_id, data=schemas.WarehouseAccessOverride(**values),
        )

    async def invitation_get(self, invitation_id: str):
        return await self.client.organ_invitation_get(invitation_id=invitation_id)

    async def application_get(self, application_id: str):
        return await self.client.organ_application_get(application_id=application_id)

    async def invitation_list(self, scope: str, page: int = 0):
        return self._checked_response(await self.client.organ_invitation_list(
            scope=scope, page=page, per_page=8,
        ))

    async def invitation_create(self, user_id: int):
        return self._checked_response(await self.client.organ_invitation_create(
            purpose_user_id=user_id,
        ))

    async def invitation_action(self, invitation_id: str, action: str):
        methods = {
            'accept': self.client.organ_invitation_accept,
            'decline': self.client.organ_invitation_decline,
            'revoke': self.client.organ_invitation_revoke,
        }
        return self._checked_response(await methods[action](invitation_id=invitation_id))

    async def application_list(self, scope: str, page: int = 0):
        return self._checked_response(await self.client.organ_application_list(
            scope=scope, page=page, per_page=8,
        ))

    async def application_create(self, organ_id: int):
        return self._checked_response(await self.client.organ_application_create(
            organ_id=organ_id,
        ))

    async def application_action(self, application_id: str, action: str):
        methods = {
            'accept': self.client.organ_application_accept,
            'decline': self.client.organ_application_decline,
            'revoke': self.client.organ_application_revoke,
        }
        return self._checked_response(await methods[action](application_id=application_id))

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

    def _checked_response(self, result):
        if isinstance(result, schemas.BaseExceptionResponse):
            raise CoreError(result.message, status_code=result.status_code)
        if isinstance(result, schemas.HTTPValidationError):
            reason = '\n'.join(error.msg for error in result.detail)
            raise CoreError(reason, status_code=422)
        return result

    async def button_permissions(self) -> schemas.ForButtons:
        try:
            result = await self.info(purpose_tg_id=self.tg_id)
        except CoreError as error:
            if error.code != 458:
                raise
        else:
            if result.for_buttons is not None:
                return result.for_buttons
        return schemas.ForButtons(organ_id=None, news_paper_id=None)

    async def quest(self):
        return self._checked_response(await self.client.organ_quest())

    async def quest_ranking(self, weeks_ago: int, page: int):
        return self._checked_response(await self.client.organ_quest_ranking(
            weeks_ago=weeks_ago, page=page, per_page=10,
        ))

    async def chronicle(
        self, *, organ_id: int | None, page: int, per_page: int, event_type: str | None,
    ) -> schemas.AnswerOrganChronicle:
        result = await self.client.organ_chronicle(
            organ_id=organ_id, page=page, per_page=per_page, event_type=event_type,
        )
        return self._checked_response(result)

    async def chronicle_event(self, event_id: int, *, organ_id: int) -> schemas.OrganEvent:
        result = await self.client.organ_chronicle_event(event_id=event_id, organ_id=organ_id)
        return self._checked_response(result)

    async def restore_chronicle(self) -> schemas.OrganChronicleRestoreResult:
        return self._checked_response(await self.client.organ_chronicle_restore())

    async def announcement_access(self) -> schemas.AnswerOrganAnnouncementAccess:
        result = await self.client.organ_announcement_access()
        return self._checked_response(result)

    async def announcement_send(self, text: str) -> schemas.AnswerOrganAnnouncement:
        result = await self.client.organ_announcement_send(
            data=schemas.QueryOrganAnnouncement(text=text),
        )
        return self._checked_response(result)
