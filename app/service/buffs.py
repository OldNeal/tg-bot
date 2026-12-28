from app.logic.buffs import BuffLogic
from app.exception.base import PermissionError
from app.service.base import BaseService, AnswerBody
from app.tg.buttons.buffs import BuffIKB
from app.tg.callback.buffs import buff_token
from app.tg.text.buffs import BuffText
from app.tg.fsm.utils import OrganFSM


class BuffService(BaseService):
    logic_class = BuffLogic
    text_class = BuffText
    ikb_class = BuffIKB

    async def page(self, history: bool = False, page: int = 0, part: int = 0, user_id: int = 0):
        if user_id and user_id != self.user_id and not self.tg_id_in_admins:
            raise PermissionError()
        data = await self.logic.list(history=False, page=max(page, 0), user_id=user_id)
        if data.page >= max(data.pages, 1):
            data = await self.logic.list(history=False, page=max(data.pages - 1, 0), user_id=user_id)
        return await self.answer([AnswerBody(
            text=self.text.page(data), data=data, reply_markup=self.IKB.page(data, user_id),
        )])

    async def card(self, page: int, token: str, user_id: int = 0):
        if user_id and user_id != self.user_id and not self.tg_id_in_admins:
            raise PermissionError()
        data = await self.logic.list(history=False, page=max(page, 0), user_id=user_id)
        item = next((item for item in data.items if buff_token(item.definition) == token), None)
        if item is None:
            return await self.page(page=page, user_id=user_id)
        item = await self.logic.detail(item.definition, user_id=user_id)
        return await self.answer([AnswerBody(
            text=self.text.card(item), data=item, reply_markup=self.IKB.card(data.page, user_id),
        )])

    async def organ_page(self, context_ref: str, page: int = 0):
        context = await OrganFSM(self.state).recall_navigation(context_ref)
        if context is None or 'organ_id' not in context:
            return await self.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
        organ = await self.logic.organ_info(context['organ_id'])
        if not organ.for_buttons or not organ.for_buttons.is_member or organ.for_buttons.organ_id != context['organ_id']:
            return await self.callback.answer('Вы больше не состоите в этой организации.', show_alert=True)
        data = await self.logic.organ_list(page=max(page, 0))
        if data.page >= max(data.pages, 1):
            data = await self.logic.organ_list(page=max(data.pages - 1, 0))
        return await self.answer([AnswerBody(
            text=self.text.organ_page(data), data=data,
            reply_markup=self.IKB.organ_page(data, context['organ_id'], context_ref, context.get('card_ref') or ''),
        )])

    async def organ_card(self, context_ref: str, page: int, token: str):
        context = await OrganFSM(self.state).recall_navigation(context_ref)
        if context is None or 'organ_id' not in context:
            return await self.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
        organ = await self.logic.organ_info(context['organ_id'])
        if not organ.for_buttons or not organ.for_buttons.is_member or organ.for_buttons.organ_id != context['organ_id']:
            return await self.callback.answer('Вы больше не состоите в этой организации.', show_alert=True)
        data = await self.logic.organ_list(page=max(page, 0))
        item = next((item for item in data.items if buff_token(item.definition) == token), None)
        if item is None:
            return await self.organ_page(context_ref, page)
        return await self.answer([AnswerBody(
            text=self.text.card(item), data=item,
            reply_markup=self.IKB.organ_card(data.page, context_ref),
        )])
