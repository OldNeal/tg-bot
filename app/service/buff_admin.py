import math
from html import escape
from secrets import token_hex

from aiogram.enums import ChatType

from app.core.schemas import BuffGrantInput
from app.exception.base import PermissionError
from app.exception.promocode import PromoCodeInputError
from app.logic.buff_admin import BuffAdminLogic
from app.service.base import BaseService
from app.tg.buttons.buff_admin import BuffAdminIKB
from app.tg.fsm.state import BuffAdminState
from app.tg.fsm.utils import BuffAdminFSM
from app.tg.text.buff_admin import BuffAdminText
from app.validate.tg import AnswerBody


class BuffAdminService(BaseService):
    logic_class = BuffAdminLogic
    text_class = BuffAdminText
    ikb_class = BuffAdminIKB
    fsm_class = BuffAdminFSM

    def guard(self):
        if not self.tg_id_in_admins or self.chat.type != ChatType.PRIVATE:
            raise PermissionError()
        self.logic.redact_kwargs(is_admin=True)

    async def show(self, text, buttons, state=BuffAdminState.menu):
        ref = token_hex(4)
        await self.fsm.update_data(ref=ref)
        await self.fsm.set_state(state)
        return await self.answer([AnswerBody(text=text, reply_markup=self.IKB.new.menu(ref, buttons))])

    async def start(self):
        self.guard()
        await self.fsm.clear_this_state()
        await self.catalog()

    async def catalog(self, page=0):
        self.guard()
        entries = await self.logic.catalog()
        if page < 0 or (page and page * 5 >= len(entries)):
            raise PromoCodeInputError(detail='некорректная страница.')
        await self.fsm.update_data(entries=[e.model_dump() for e in entries], page=page)
        selected = entries[page * 5:(page + 1) * 5]
        text = '<b>✨ Каталог эффектов</b>\nВыберите эффект, чтобы открыть его карточку.'
        if selected:
            text += '\n\n' + '\n\n'.join(self.text.catalog(selected))
        else:
            text += '\nКаталог пуст.'
        buttons = [(f'✨ {e.name[:40]}', 'pick', i) for i, e in enumerate(selected, page * 5)]
        if page:
            buttons.append(('⬅️ Назад', 'catalog', page - 1))
        if (page + 1) * 5 < len(entries):
            buttons.append(('➡️ Далее', 'catalog', page + 1))
        await self.show(text, buttons)

    async def card(self):
        entry = await self.fsm.get_value('entry')
        if not entry:
            raise PromoCodeInputError(detail='эффект не найден, откройте каталог заново.')
        from app.core.schemas import BuffCatalogEntry
        text = self.text.catalog([BuffCatalogEntry.model_validate(entry)])[0]
        await self.show(text, [
            ('✨ Выдать эффект', 'give', 0),
            ('↩️ К каталогу', 'catalog', await self.fsm.get_value('page', 0)),
        ])

    async def action(self, call):
        self.guard()
        if call.ref != await self.fsm.get_value('ref'):
            raise PromoCodeInputError(detail='эта кнопка устарела, откройте каталог заново.')
        state = await self.fsm.get_state()
        if call.action == 'catalog':
            return await self.catalog(call.value)
        if call.action == 'card':
            return await self.card()
        if call.action == 'pick' and state == BuffAdminState.menu.state:
            entries = await self.fsm.get_value('entries', [])
            if not 0 <= call.value < len(entries):
                raise PromoCodeInputError(detail='эффект не найден.')
            entry = entries[call.value]
            await self.fsm.update_data(entry=entry)
            return await self.card()
        if call.action == 'give' and state == BuffAdminState.menu.state:
            entry = await self.fsm.get_value('entry')
            if not entry:
                raise PromoCodeInputError(detail='эффект не найден.')
            scopes = entry.get('scopes') or list(self.text.scopes)
            buttons = [(self.text.scopes[s], 'scope', i) for i, s in enumerate(self.text.scopes) if s in scopes]
            buttons.append(('↩️ К каталогу', 'catalog', await self.fsm.get_value('page', 0)))
            return await self.show(f'<b>{escape(entry["name"])}</b>\nВыберите получателя.', buttons)
        if call.action == 'scope' and state == BuffAdminState.menu.state:
            entry = await self.fsm.get_value('entry')
            scopes = list(self.text.scopes)
            if not entry or not 0 <= call.value < len(scopes) or (entry.get('scopes') and scopes[call.value] not in entry['scopes']):
                raise PromoCodeInputError(detail='получатель недоступен.')
            scope = scopes[call.value]
            await self.fsm.update_data(scope=scope)
            target = 'Для всех игроков укажите -' if scope == 'global' else 'Укажите внутренний ID получателя'
            prompt = (f'<b>{escape(entry["name"])}</b> · {self.text.scopes[scope]}\n\n{target}, затем через пробел величину, срок в секундах и число применений. '
                      'Для значений по умолчанию укажите -. Число применений доступно только игроку.\n\nПример: <code>123 - 3600 -</code>\nИсточник: Администратор')
            return await self.show(prompt, [('↩️ К каталогу', 'catalog', await self.fsm.get_value('page', 0))], BuffAdminState.input)
        if call.action == 'confirm' and state == BuffAdminState.confirm.state:
            values = await self.fsm.get_value('values')
            await self.fsm.set_state(BuffAdminState.menu)
            await self.fsm.update_data(ref=None)
            result = await self.logic.grant(BuffGrantInput(**values))
            return await self.show('✅ Эффект выдан\n\n' + self.text.grant(result), [('↩️ К эффекту', 'card', 0)])
        raise PromoCodeInputError(detail='эта кнопка устарела.')

    async def input(self):
        self.guard()
        scope = await self.fsm.get_value('scope')
        entry = await self.fsm.get_value('entry')
        try:
            target, magnitude, duration, uses = (self.message.text or '').split()
            target = None if target == '-' else int(target)
            magnitude = None if magnitude == '-' else float(magnitude.replace(',', '.'))
            duration = None if duration == '-' else int(duration)
            uses = None if uses == '-' else int(uses)
            if ((scope == 'global') != (target is None) or (target is not None and target <= 0)
                or (magnitude is not None and (not math.isfinite(magnitude) or magnitude <= 0))
                or (duration is not None and not 0 < duration <= 2147483647)
                or (uses is not None and (scope != 'personal' or not 0 < uses <= 2147483647))):
                raise ValueError
        except (ValueError, TypeError):
            raise PromoCodeInputError(detail='введите четыре значения: ID, величина, срок в секундах, применения; необязательные значения обозначьте -.') from None
        values = dict(definition=entry['definition'], scope=scope, target_id=target, source='Администратор', magnitude=magnitude, duration_seconds=duration, uses=uses)
        await self.fsm.update_data(values=values)
        text = (f'<b>Подтвердите выдачу</b>\n{escape(entry["name"])} · {self.text.scopes[scope]}'
                f'\nID: {target if target is not None else "все"}\nВеличина: {magnitude if magnitude is not None else "по умолчанию"}'
                f'\nСрок: {duration if duration is not None else "по умолчанию"} сек.\nПрименения: {uses if uses is not None else "по умолчанию"}')
        return await self.show(text, [('✅ Выдать', 'confirm', 0), ('↩️ К каталогу', 'catalog', await self.fsm.get_value('page', 0))], BuffAdminState.confirm)
