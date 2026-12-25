from datetime import datetime, timedelta

from app.logic.base import BaseLogic
from app.logic.utils import class_decor

@class_decor
class BeyonderLogic(BaseLogic):
    async def info(self, purpose_tg_id: int | None = None, *, user_id: int | None = None):
        if user_id is None:
            user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_info(headers={'user_id': str(user_id)})

    async def advancement_history(self, user_id: int, page: int, per_page: int):
        return await self.client.advancement_history(user_id, page=page, per_page=per_page)

    async def create_advancement_history(self, user_id, data):
        return await self.client.advancement_create(data, user_id, headers=self.admin_headers(is_admin=True))

    async def restore_advancement_history(self):
        return await self.client.advancement_restore()

    async def study_method_action(self, points: int):
        return await self.client.beyonder_study_method_action(points)

    async def meditate(self, points: int):
        return await self.client.beyonder_meditate(points)

    async def path(self, name: str | None = None, id: int | None = None):
        return await self.client.get_path(name=name, id=id)

    async def ga(self, name: str | None = None, id: int | None = None):
        return await self.client.get_ga(name=name, id=id)

    async def drink(self, purpose_tg_id: int | None = None, path_name: str | None = None, path_id: int | None = None, seq: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_drink(user_id, path_name, path_id, seq, headers=self.admin_headers())

    async def promotion_preview(self, user_id: int, path_name: str, seq: int | None = None, admin: bool = False):
        return await self.client.beyonder_promotion_preview(
            path_name=path_name, seq=seq, headers={'user_id': str(user_id), 'is_admin': str(admin).lower()},
        )

    async def upseq(self, purpose_tg_id: int | None = None, path_name: str | None = None, seq: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_upseq(user_id, path_name, seq, headers=self.admin_headers())

    async def dowseq(self, purpose_tg_id: int | None = None, path_name: str | None = None, seq: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_dowseq(user_id, path_name, seq, headers=self.admin_headers())
    
    async def kill(self, purpose_tg_id: int | None = None, is_admin: bool = False):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_kill(user_id, headers=self.admin_headers(is_admin=is_admin))

    async def time_info(self, purpose_tg_id: int | None = None, to_raise: bool | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_time_info(to_raise, headers={'user_id': str(user_id)})
    
    async def time_redact(self, duration: timedelta, operator: str = '+', purpose_tg_id: int | None = None):
        seconds = duration.total_seconds()
        if seconds < 0:
            operator = '-'
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_time_redact(abs(seconds), operator, user_id, headers=self.admin_headers())
    
    async def time_replace(self, datetime_arg: datetime, purpose_tg_id: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.beyonder_time_replace(datetime_arg.isoformat(), user_id, headers=self.admin_headers())

    async def list(self, path_id: int, page: int | None = None):
        return await self.client.beyonder_list(path_id, page=page)
