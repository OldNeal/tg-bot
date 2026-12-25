import math
import shlex
from html import escape
from secrets import token_hex

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest

from app.core.schemas import BuffGrantInput
from app.exception.base import PermissionError
from app.exception.promocode import PromoCodeInputError
from app.exception.args import DurationFormatError
from app.logic.buff_admin import BuffAdminLogic
from app.service.base import BaseService
from app.tg.args.func import parse_positive_duration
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

    async def command(self, raw):
        self.guard()
        usage = (
            '✨ <b>Управление эффектами</b>\n\n'
            '<code>/buff catalog</code> — каталог\n'
            '<code>/buff list [страница]</code> — выдачи и их ID\n'
            '<code>/buff player ID [страница]</code> — эффекты игрока\n'
            '<code>/buff revoke ID</code> — снять выдачу\n'
            '<code>/buff grant КОД ОБЛАСТЬ ID [ВЕЛИЧИНА] [СРОК] [ПРИМЕНЕНИЯ]</code> — выдать\n\n'
            'Область: personal, organization, chat, server или global. '
            'Для global вместо ID укажите <code>-</code>. Необязательные значения можно заменить на <code>-</code>. '
            'Срок: например, <code>1d4h</code>; ID игрока — внутренний ID Core.'
        )
        try:
            args = shlex.split(raw)
            action = args.pop(0).lower()
            if action in ('help', 'помощь') and not args:
                text = usage
            elif action in ('catalog', 'каталог') and not args:
                return await self.catalog()
            elif action in ('list', 'список') and len(args) <= 1:
                page = int(args[0]) - 1 if args else 0
                if page < 0:
                    raise ValueError
                result = await self.logic.grants(page)
                text = self.text.grants(result)
            elif action in ('player', 'игрок') and 1 <= len(args) <= 2:
                user_id = int(args[0])
                page = int(args[1]) - 1 if len(args) == 2 else 0
                if user_id <= 0 or page < 0:
                    raise ValueError
                result = await self.logic.player_buffs(user_id, page)
                text = f'✨ <b>Эффекты игрока #{user_id}</b>\n\n'
                text += '\n'.join(f'• {escape(item.name)} — {escape(item.bonus)}' for item in result.items) or 'Эффекты не найдены.'
                if result.pages > 1:
                    text += f'\n\nСтраница {result.page + 1} из {result.pages}'
            elif action in ('revoke', 'снять') and len(args) == 1:
                grant_id = int(args[0])
                if grant_id <= 0:
                    raise ValueError
                result = await self.logic.revoke(grant_id)
                text = '✅ Выдача снята\n\n' + self.text.grant(result) if result.status == 'revoked' else 'Выдача уже не действует.\n\n' + self.text.grant(result)
            elif action in ('grant', 'выдать') and 3 <= len(args) <= 6:
                definition, scope, target = args[:3]
                optional = (args[3:] + ['-', '-', '-'])[:3]
                magnitude = None if optional[0] == '-' else float(optional[0].replace(',', '.'))
                duration = None if optional[1] == '-' else parse_positive_duration(optional[1].lower() + ('s' if optional[1].isdecimal() else ''))
                uses = None if optional[2] == '-' else int(optional[2])
                target_id = None if target == '-' else int(target)
                if (scope not in self.text.scopes or (scope == 'global') != (target_id is None)
                        or (target_id is not None and not 0 < target_id <= 2147483647)
                        or (magnitude is not None and (not math.isfinite(magnitude) or magnitude <= 0))
                        or (uses is not None and (scope != 'personal' or not 0 < uses <= 2147483647))
                        or (duration is not None and duration > 3153600000)):
                    raise ValueError
                result = await self.logic.grant(BuffGrantInput(definition=definition, scope=scope, target_id=target_id,
                    source='Администратор', magnitude=magnitude, duration_seconds=duration, uses=uses))
                text = '✅ Эффект выдан\n\n' + self.text.grant(result)
            else:
                text = usage
        except (ValueError, IndexError, DurationFormatError):
            text = '❌ Не удалось разобрать аргументы.\n\n' + usage
        return await self.answer([AnswerBody(text=text)])

    async def show(self, text, buttons, state=BuffAdminState.menu):
        previous = await self.fsm.get_message()
        ref = token_hex(4)
        await self.fsm.update_data(ref=ref)
        await self.fsm.set_state(state)
        messages = await self.answer([AnswerBody(text=text, reply_markup=self.IKB.new.menu(ref, buttons))])
        if messages:
            current = (messages[-1].chat.id, messages[-1].message_id)
            await self.fsm.save_message(*current)
            if all(previous) and previous != current:
                try:
                    await self.bot.delete_message(*previous)
                except TelegramBadRequest:
                    pass
        return messages

    async def start(self):
        self.guard()
        previous = await self.fsm.get_message()
        if all(previous):
            try:
                await self.bot.delete_message(*previous)
            except TelegramBadRequest:
                pass
        await self.fsm.clear_this_state()
        await self.catalog()

    async def catalog(self, page=0):
        self.guard()
        entries = await self.logic.catalog()
        if page < 0 or (page and page * 5 >= len(entries)):
            raise PromoCodeInputError(detail='некорректная страница.')
        await self.fsm.update_data(entries=[e.model_dump() for e in entries], page=page)
        selected = entries[page * 5:(page + 1) * 5]
        text = '✨ <b>Каталог эффектов</b>'
        if selected:
            pages = (len(entries) + 4) // 5
            text += f'\nВыберите эффект. Страница {page + 1} из {pages}.'
        else:
            text += '\nВ каталоге пока нет эффектов.'
        buttons = [(e.name[:40], 'pick', i) for i, e in enumerate(selected, page * 5)]
        buttons.append(('📋 Выдачи эффектов', 'grants', 0))
        if page:
            buttons.append(('⬅️ Назад', 'catalog', page - 1))
        if (page + 1) * 5 < len(entries):
            buttons.append(('➡️ Далее', 'catalog', page + 1))
        await self.show(text, buttons)

    async def grants(self, page=0):
        self.guard()
        result = await self.logic.grants(max(page, 0))
        if result.pages and page >= result.pages:
            return await self.grants(result.pages - 1)
        buttons = [(f'🔍 #{entry.id} · {entry.definition[:25]}', 'grant_card', entry.id)
                   for entry in result.items]
        if page > 0:
            buttons.append(('⬅️ Назад', 'grants', page - 1))
        if page + 1 < result.pages:
            buttons.append(('➡️ Далее', 'grants', page + 1))
        buttons.append(('↩️ К каталогу', 'catalog', 0))
        await self.fsm.update_data(grants_page=page, grants=[entry.model_dump() for entry in result.items])
        return await self.show(self.text.grants(result), buttons)

    async def card(self):
        entry = await self.fsm.get_value('entry')
        if not entry:
            raise PromoCodeInputError(detail='эффект не найден, откройте каталог заново.')
        from app.core.schemas import BuffCatalogEntry
        text = self.text.card(BuffCatalogEntry.model_validate(entry))
        await self.show(text, [
            ('✨ Выдать эффект', 'give', 0),
            ('↩️ К каталогу', 'catalog', await self.fsm.get_value('page', 0)),
        ])

    async def action(self, call):
        self.guard()
        if call.ref != await self.fsm.get_value('ref'):
            return await self.catalog()
        state = await self.fsm.get_state()
        if call.action == 'catalog':
            return await self.catalog(call.value)
        if call.action == 'grants':
            return await self.grants(call.value)
        if call.action == 'grant_card' and state == BuffAdminState.menu.state:
            entries = await self.fsm.get_value('grants', [])
            entry = next((entry for entry in entries if entry['id'] == call.value), None)
            if entry is None:
                return await self.grants(await self.fsm.get_value('grants_page', 0))
            from app.core.schemas import BuffGrantInfo
            buttons = []
            if entry['status'] == 'active':
                buttons.append(('❌ Снять выдачу', 'revoke_confirm', call.value))
            buttons.append(('↩️ К выдачам', 'grants', await self.fsm.get_value('grants_page', 0)))
            return await self.show(self.text.grant(BuffGrantInfo.model_validate(entry)), buttons)
        if call.action == 'revoke_confirm' and state == BuffAdminState.menu.state:
            entries = await self.fsm.get_value('grants', [])
            entry = next((entry for entry in entries if entry['id'] == call.value), None)
            if entry is None or entry['status'] != 'active':
                return await self.grants(await self.fsm.get_value('grants_page', 0))
            from app.core.schemas import BuffGrantInfo
            return await self.show('Снять эту выдачу?\n\n' + self.text.grant(BuffGrantInfo.model_validate(entry)), [
                ('✅ Снять', 'revoke', call.value), ('↩️ Назад', 'grant_card', call.value),
            ])
        if call.action == 'revoke' and state == BuffAdminState.menu.state:
            entries = await self.fsm.get_value('grants', [])
            if not any(entry['id'] == call.value and entry['status'] == 'active' for entry in entries):
                return await self.grants(await self.fsm.get_value('grants_page', 0))
            await self.fsm.update_data(ref=None)
            result = await self.logic.revoke(call.value)
            return await self.show(('✅ Выдача снята\n\n' if result.status == 'revoked' else 'Выдача уже не действует.\n\n') + self.text.grant(result), [
                ('↩️ К выдачам', 'grants', await self.fsm.get_value('grants_page', 0)),
            ])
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
            values = dict(definition=entry['definition'], scope=scope, target_id=None, source='Администратор', magnitude=None, duration_seconds=None, uses=None)
            await self.fsm.update_data(scope=scope, values=values)
            return await self.prompt_step('magnitude' if scope == 'global' else 'target_id')
        if call.action == 'default' and state == BuffAdminState.input.state:
            return await self.accept_input('-')
        if call.action == 'confirm' and state == BuffAdminState.confirm.state:
            values = await self.fsm.get_value('values')
            await self.fsm.set_state(BuffAdminState.menu)
            await self.fsm.update_data(ref=None)
            result = await self.logic.grant(BuffGrantInput(**values))
            return await self.show('✅ Эффект выдан\n\n' + self.text.grant(result), [('↩️ К эффекту', 'card', 0)])
        return await self.catalog()

    async def input(self):
        self.guard()
        result = await self.accept_input((self.message.text or '').strip())
        try:
            await self.bot.delete_message(self.message.chat.id, self.message.message_id)
        except TelegramBadRequest:
            pass
        return result

    async def prompt_step(self, step):
        entry = await self.fsm.get_value('entry')
        scope = await self.fsm.get_value('scope')
        await self.fsm.update_data(step=step)
        prompts = {
            'target_id': '👤 Введите внутренний ID получателя',
            'magnitude': '📊 Введите величину эффекта — число больше нуля',
            'duration_seconds': '⏳ Введите срок действия, например <code>1d4h7s</code>',
            'uses': '🔢 Введите число применений — целое число больше нуля',
        }
        text = f'<b>{escape(entry["name"])}</b> · {self.text.scopes[scope]}\n\n{prompts[step]}'
        buttons = []
        if step != 'target_id':
            text += '\nДля значения по умолчанию нажмите кнопку ниже или отправьте <code>-</code>.'
            buttons.append(('⚙️ По умолчанию', 'default', 0))
        buttons.append(('↩️ К каталогу', 'catalog', await self.fsm.get_value('page', 0)))
        return await self.show(text, buttons, BuffAdminState.input)

    async def accept_input(self, raw):
        step = await self.fsm.get_value('step')
        values = await self.fsm.get_value('values')
        if not values or step not in ('target_id', 'magnitude', 'duration_seconds', 'uses'):
            raise PromoCodeInputError(detail='начните выдачу эффекта заново.')
        try:
            if raw == '-' and step != 'target_id':
                value = None
            elif step == 'magnitude':
                value = float(raw.replace(',', '.'))
                if not math.isfinite(value) or value <= 0:
                    raise ValueError
            elif step == 'duration_seconds':
                value = parse_positive_duration(raw.lower() + ('s' if raw.isdecimal() else ''))
            else:
                value = int(raw)
                if value <= 0 or (step != 'target_id' and value > 2147483647):
                    raise ValueError
            if step == 'uses' and values['scope'] != 'personal':
                raise ValueError
        except (ValueError, TypeError):
            raise PromoCodeInputError(detail='введите корректное положительное число' + ('.' if step == 'target_id' else ' или укажите - для значения по умолчанию.')) from None
        values[step] = value
        await self.fsm.update_data(values=values)
        next_steps = {'target_id': 'magnitude', 'magnitude': 'duration_seconds'}
        if step in next_steps:
            return await self.prompt_step(next_steps[step])
        if step == 'duration_seconds' and values['scope'] == 'personal':
            return await self.prompt_step('uses')
        entry = await self.fsm.get_value('entry')
        duration = values['duration_seconds']
        text = (f'✨ <b>Подтверждение выдачи</b>\n\n<b>{escape(entry["name"])}</b> · {self.text.scopes[values["scope"]]}'
                f'\n\n<blockquote>👤 Получатель: {values["target_id"] if values["target_id"] is not None else "все игроки"}'
                f'\n📊 Величина: {values["magnitude"] if values["magnitude"] is not None else "по умолчанию"}'
                f'\n⏳ Срок: {self.text.format_duration(duration) if duration is not None else "по умолчанию"}'
                + (f'\n🔢 Применения: {values["uses"] if values["uses"] is not None else "по умолчанию"}' if values['scope'] == 'personal' else '')
                + '\n📌 Источник: Администратор</blockquote>\n\nПодтвердите выдачу эффекта.')
        return await self.show(text, [('✅ Выдать', 'confirm', 0), ('↩️ К каталогу', 'catalog', await self.fsm.get_value('page', 0))], BuffAdminState.confirm)
