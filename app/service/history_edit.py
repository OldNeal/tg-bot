from datetime import datetime

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest

from app.core.schemas import AdvancementSequenceInput, CreateAdvancement
from app.exception.base import PermissionError
from app.exception.history_edit import HistoryInputError
from app.service.base import AnswerBody
from app.service.beyonder import BeyonderService
from app.tg.buttons.history_edit import HistoryEditIKB
from app.tg.fsm.state import BeyonderState
from app.tg.fsm.utils import HistoryEditFSM
from app.tg.text.history_edit import HistoryEditText, PROMPTS


FIELDS = ('user', 'date', 'old', 'new', 'note')

def parse_field(field, raw):
    raw = str(raw).strip()
    try:
        if field == 'user':
            value = int(raw)
            if not 0 < value <= 2147483647:
                raise ValueError
            return value
        if field == 'date':
            value = datetime.fromisoformat(raw.replace('Z', '+00:00'))
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError
            return value.isoformat()
        if field in ('old', 'new'):
            if raw == '-':
                return None
            path, number = raw.split(':')
            path, number = int(path), int(number)
            if not 0 < path <= 2147483647 or not -1 <= number <= 9:
                raise ValueError
            return {'path_id': path, 'number': number}
        if field == 'note':
            if raw == '-':
                return None
            if not raw or len(raw) > 1000:
                raise ValueError
            return raw
    except (ValueError, OverflowError):
        raise HistoryInputError(detail=PROMPTS[field]) from None
    raise HistoryInputError(detail='Неизвестное поле.')


class HistoryEditService(BeyonderService):
    fsm_class = HistoryEditFSM

    def guard_history(self):
        if not self.tg_id_in_admins:
            raise PermissionError()
        if self.chat.type != ChatType.PRIVATE:
            raise HistoryInputError(detail='Команда доступна в личном чате с ботом.')

    async def history_show(self, text, confirm=False, controls=True):
        old_chat, old_message = await self.fsm.get_message()
        messages = await self.answer([AnswerBody(text=text, reply_markup=HistoryEditIKB(self.tg_id).editor(confirm) if controls else None)])
        if messages:
            await self.fsm.save_message(messages[-1].chat.id, messages[-1].message_id)
        if old_chat and old_message and not (self.callback and self.message.chat.id == old_chat and self.message.message_id == old_message):
            try:
                await self.bot.delete_message(old_chat, old_message)
            except TelegramBadRequest as error:
                if 'message to delete not found' not in error.message.lower():
                    raise
        return messages

    async def history_start(self, values):
        self.guard_history()
        parsed = {key: parse_field(key, value) for key, value in values.items() if value is not None}
        await self.fsm.clear_this_state()
        await self.fsm.update_data(history_values=parsed)
        return await self.history_next()

    async def history_next(self):
        values = await self.fsm.get_value('history_values', {})
        for field in FIELDS:
            if field not in values:
                await self.fsm.update_data(history_field=field)
                await self.fsm.set_state(BeyonderState.history_input)
                return await self.history_show(HistoryEditText.prompt(field))
        await self.fsm.set_state(BeyonderState.history_confirm)
        return await self.history_show(HistoryEditText.confirmation(values), confirm=True)

    async def history_input(self):
        self.guard_history()
        field = await self.fsm.get_value('history_field')
        if field not in FIELDS:
            raise HistoryInputError(detail='Меню устарело, повторите команду /history_add.')
        value = parse_field(field, self.message.text or '')
        values = await self.fsm.get_value('history_values', {})
        values[field] = value
        await self.fsm.update_data(history_values=values)
        return await self.history_next()

    async def history_finish(self, confirm):
        self.guard_history()
        state = await self.fsm.get_state()
        if state not in (BeyonderState.history_input.state, BeyonderState.history_confirm.state) or (confirm and state != BeyonderState.history_confirm.state):
            raise HistoryInputError(detail='Меню устарело, повторите команду /history_add.')
        if await self.fsm.get_message() != (self.message.chat.id, self.message.message_id):
            raise HistoryInputError(detail='Меню устарело, повторите команду /history_add.')
        if confirm:
            values = await self.fsm.get_value('history_values', {})
            if any(field not in values for field in FIELDS):
                raise HistoryInputError(detail='Данные неполные, повторите команду /history_add.')
            body = CreateAdvancement(occurred_at=values['date'], old=AdvancementSequenceInput(**values['old']) if values['old'] else None, new=AdvancementSequenceInput(**values['new']) if values['new'] else None, note=values['note'])
            result = await self.logic.create_advancement_history(values['user'], body)
            text = HistoryEditText.added(result.id)
        else:
            text = HistoryEditText.cancelled
        await self.fsm.set_state()
        await self.history_show(text, controls=False)
        await self.fsm.clear_this_state()
