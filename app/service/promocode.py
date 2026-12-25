from secrets import token_hex

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest
from pydantic import ValidationError

from app.core.schemas import QueryPromoCodeCreate
from app.tg.args.func import parse_positive_duration
from app.exception.base import PermissionError
from app.exception.promocode import (
    PromoCodeInputError, PromoCodePrivateChatError,
    PromoCodeNotFoundError, PromoCodeAlreadyExistsError,
)
from app.logic.promocode import PromoCodeLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.promocode import PromoCodeIKB
from app.tg.fsm.utils import PromoCodeFSM
from app.tg.fsm.state import PromoCodeState
from app.tg.text.promocode import PromoCodeText


MAX_PROMOCODE_VALUE = 2_147_483_647


class PromoCodeService(BaseService):
    logic_class: type[PromoCodeLogic] = PromoCodeLogic
    logic: PromoCodeLogic
    text_class: type[PromoCodeText] = PromoCodeText
    text: type[PromoCodeText]
    ikb_class: type[PromoCodeIKB] = PromoCodeIKB
    IKB: PromoCodeIKB
    fsm_class: type[PromoCodeFSM] = PromoCodeFSM
    fsm: PromoCodeFSM

    fields = (
        'code', 'total_activation_limit', 'user_activation_limit',
        'activation_cooldown_seconds', 'items',
    )

    def guard(self, admin: bool = False):
        if self.chat.type != ChatType.PRIVATE:
            raise PromoCodePrivateChatError()
        if admin and not self.tg_id_in_admins:
            raise PermissionError()
        if admin:
            self.logic.redact_kwargs(is_admin=True)

    async def show(self, text, **controls):
        if 'menu' not in controls:
            controls['menu'] = await self.fsm.get_value('from_menu', False)
        return await self.answer([AnswerBody(text=text, reply_markup=self.IKB.new.controls(**controls))])

    async def delete_previous_prompt(self):
        chat_id, message_id = await self.fsm.get_message()
        if chat_id and message_id and not (
            self.callback and self.message.chat.id == chat_id and self.message.message_id == message_id
        ):
            try:
                await self.bot.delete_message(chat_id, message_id)
            except TelegramBadRequest:
                pass

    async def answer(self, answer_body_list):
        messages = await super().answer(answer_body_list)
        await self.delete_previous_prompt()
        if messages:
            await self.fsm.save_message(messages[-1].chat.id, messages[-1].message_id)
        return messages

    async def reset(self):
        await self.delete_previous_prompt()
        await self.fsm.set_state()
        await self.fsm.clear_this_state()

    async def check_reward_state(self):
        self.guard(admin=True)
        if self.callback and await self.fsm.get_message() != (self.chat.id, self.message.message_id):
            raise PromoCodeInputError(detail='повторите команду, эта кнопка устарела.')
        if await self.fsm.get_value('mode') != 'create' or await self.fsm.get_state() not in (
            PromoCodeState.items.state, PromoCodeState.quantity.state,
            PromoCodeState.buffs.state, PromoCodeState.buff_input.state,
        ):
            raise PromoCodeInputError(detail='повторите команду, эта кнопка устарела.')

    async def inventory(self, page: int = 0):
        self.guard(admin=True)
        if page < 0:
            raise PromoCodeInputError(detail='некорректная страница.')
        data = await self.logic.inventory(page)
        await self.fsm.set_state(PromoCodeState.items)
        reward_ref = token_hex(6)
        await self.fsm.update_data(reward_page=data.page.number if data.page else page, reward_ref=reward_ref)
        selected = await self.fsm.get_value('rewards', [])
        text = self.text.inventory(data, selected)
        return await self.answer([AnswerBody(text=text, reply_markup=self.IKB.new.inventory(data, selected, reward_ref))])

    async def finish_rewards(self):
        await self.check_reward_state()
        rewards = await self.fsm.get_value('rewards', [])
        buffs = await self.fsm.get_value('buff_rewards', [])
        if not rewards and not buffs:
            raise PromoCodeInputError(detail='добавьте хотя бы один предмет или эффект.')
        values = await self.fsm.get_value('values', {})
        values['items'] = [
            {'item_id': item['item_id'], 'quantity': item['quantity']}
            for item in rewards
        ]
        values['buffs'] = [{k: b[k] for k in ('definition', 'magnitude', 'duration_seconds', 'uses')} for b in buffs]
        await self.fsm.update_data(values=values)
        return await self.next_input()

    async def remove_reward(self, item_id: int, page: int):
        await self.check_reward_state()
        rewards = await self.fsm.get_value('rewards', [])
        await self.fsm.update_data(rewards=[item for item in rewards if item['item_id'] != item_id])
        return await self.inventory(page)

    async def select_reward(self, item_id: int, page: int):
        await self.check_reward_state()
        item = await self.logic.inventory_item(item_id)
        if not item.quantity:
            raise PromoCodeInputError(detail='этого предмета нет в инвентаре.')
        reward_ref = token_hex(6)
        await self.fsm.update_data(reward_item_id=item.item_id, reward_page=page, reward_ref=reward_ref)
        await self.fsm.set_state(PromoCodeState.quantity)
        return await self.answer([AnswerBody(
            text=self.text.enter_quantity(item),
            reply_markup=self.IKB.new.quantity(reward_ref),
        )])

    async def buffs(self, page=0):
        await self.check_reward_state()
        entries = [e for e in await self.logic.buff_catalog() if e.scopes is None or 'personal' in e.scopes]
        if page < 0 or (page and page * 8 >= len(entries)):
            raise PromoCodeInputError(detail='некорректная страница.')
        ref = token_hex(6)
        await self.fsm.update_data(buff_catalog=[e.model_dump() for e in entries], buff_page=page, reward_ref=ref)
        await self.fsm.set_state(PromoCodeState.buffs)
        selected = await self.fsm.get_value('buff_rewards', [])
        return await self.answer([AnswerBody(text=self.text.buff_catalog(selected, not entries), reply_markup=self.IKB.new.buffs(entries, selected, ref, page))])

    async def buff_input(self):
        await self.check_reward_state()
        raw = (self.message.text or '').strip().split()
        try:
            if len(raw) != 3:
                raise ValueError
            magnitude = int(raw[0])
            if not 0 < magnitude <= 1_000_000:
                raise ValueError
            duration = None if raw[1] == '-' else parse_positive_duration(raw[1])
            uses = None if raw[2] == '-' else int(raw[2])
            if duration is not None and not 0 < duration <= MAX_PROMOCODE_VALUE:
                raise ValueError
            if uses is not None and not 0 < uses <= MAX_PROMOCODE_VALUE:
                raise ValueError
        except (ValueError, TypeError):
            raise PromoCodeInputError(detail='введите целую величину от 1 до 1000000, срок и число применений, например: 1 7d 10; вместо срока или применений можно указать -.') from None
        entry = await self.fsm.get_value('buff_entry')
        buffs = await self.fsm.get_value('buff_rewards', [])
        buffs = [b for b in buffs if b['definition'] != entry['definition']]
        buffs.append(dict(definition=entry['definition'], name=entry['name'], magnitude=magnitude, duration_seconds=duration, uses=uses))
        await self.fsm.update_data(buff_rewards=buffs)
        return await self.buffs(await self.fsm.get_value('buff_page', 0))

    async def reward_action(self, action: str, reward_ref: str, item_id: int = 0):
        await self.check_reward_state()
        if reward_ref != await self.fsm.get_value('reward_ref'):
            raise PromoCodeInputError(detail='повторите команду, эта кнопка устарела.')
        page = await self.fsm.get_value('reward_page', 0)
        state = await self.fsm.get_state()
        if action == 'buff' and state == PromoCodeState.buffs.state:
            entries = await self.fsm.get_value('buff_catalog', [])
            if not 0 <= item_id < len(entries):
                raise PromoCodeInputError(detail='эффект не найден.')
            entry = entries[item_id]
            await self.fsm.update_data(buff_entry=entry)
            await self.fsm.set_state(PromoCodeState.buff_input)
            return await self.answer([AnswerBody(text=self.text.enter_buff(entry), reply_markup=self.IKB.new.buff_input(reward_ref))])
        if state == PromoCodeState.buff_input.state and action in ('buff_back', 'buff_remove'):
            if action == 'buff_remove':
                entry = await self.fsm.get_value('buff_entry')
                buffs = await self.fsm.get_value('buff_rewards', [])
                await self.fsm.update_data(buff_rewards=[b for b in buffs if b['definition'] != entry['definition']])
            return await self.buffs(await self.fsm.get_value('buff_page', 0))
        if action == 'pick' and state == PromoCodeState.items.state:
            return await self.select_reward(item_id, page)
        if state == PromoCodeState.quantity.state:
            if action == 'back':
                return await self.inventory(page)
            if action == 'remove':
                item_id = await self.fsm.get_value('reward_item_id')
                if item_id is not None:
                    return await self.remove_reward(item_id, page)
        raise PromoCodeInputError(detail='повторите команду, эта кнопка устарела.')

    async def cancel(self):
        self.guard()
        from_menu = await self.fsm.get_value('from_menu', False)
        await self.reset()
        return await self.show(self.text.cancelled(), menu=from_menu)

    async def quantity_input(self):
        await self.check_reward_state()
        try:
            quantity = int((self.message.text or '').strip())
            if not 0 < quantity <= MAX_PROMOCODE_VALUE:
                raise ValueError
        except ValueError:
            raise PromoCodeInputError(detail='введите положительное целое количество.') from None
        item = await self.logic.inventory_item(await self.fsm.get_value('reward_item_id'))
        if quantity > (item.quantity or 0):
            raise PromoCodeInputError(detail='недостаточно предметов в инвентаре.')
        rewards = await self.fsm.get_value('rewards', [])
        rewards = [reward for reward in rewards if reward['item_id'] != item.item_id]
        rewards.append({
            'item_id': item.item_id, 'name': item.name, 'quantity': quantity,
            'emodzi': item.emodzi, 'custom_emodzi_id': item.custom_emodzi_id,
        })
        await self.fsm.update_data(rewards=rewards)
        return await self.inventory(await self.fsm.get_value('reward_page', 0))

    async def listing(self, page: int = 0):
        self.guard()
        if page < 0:
            raise PromoCodeInputError(detail='некорректная страница.')
        data = await self.logic.list(page)
        await self.reset()
        return await self.show(self.text.listing(data, page), page=page, has_next=data.has_next)

    async def start(self, mode, *, from_menu=False, **values):
        self.guard(admin=mode == 'create')
        if values.get('code') is not None:
            await self.check_code(values['code'], mode)
        await self.reset()
        await self.fsm.update_data(
            mode=mode,
            from_menu=from_menu,
            values={k: v for k, v in values.items() if v is not None},
        )
        return await self.next_input()

    async def next_input(self):
        mode = await self.fsm.get_value('mode')
        self.guard(admin=mode == 'create')
        values = await self.fsm.get_value('values', {})
        fields = self.fields if mode == 'create' else self.fields[:1]
        for key in fields:
            if key not in values:
                if key == 'items':
                    return await self.inventory()
                await self.fsm.update_data(field=key)
                await self.fsm.set_state(PromoCodeState.input)
                return await self.show(
                    self.text.input_prompt(key),
                    cancel=True,
                    no_cooldown=key == 'activation_cooldown_seconds',
                )
        await self.fsm.set_state(PromoCodeState.confirm)
        text = self.text.activation_confirmation(values["code"])
        if mode == 'create':
            text = self.text.confirmation(values, await self.fsm.get_value('rewards', []), await self.fsm.get_value('buff_rewards', []))
        return await self.show(text, confirm=True)

    async def skip_cooldown(self):
        self.guard(admin=True)
        if (
            await self.fsm.get_state() != PromoCodeState.input.state
            or await self.fsm.get_value('mode') != 'create'
            or await self.fsm.get_value('field') != 'activation_cooldown_seconds'
        ):
            raise PromoCodeInputError(detail='повторите команду, эта кнопка устарела.')
        values = await self.fsm.get_value('values', {})
        values['activation_cooldown_seconds'] = 0
        await self.fsm.update_data(values=values)
        return await self.next_input()

    @staticmethod
    def validate_code(code):
        if not code or any(c.isspace() for c in code):
            raise PromoCodeInputError(detail='код не должен быть пустым или содержать пробелы.')
        return code

    async def check_code(self, code, mode):
        self.guard(admin=mode == 'create')
        self.validate_code(code)
        exists = await self.logic.exists(code)
        if mode == 'create' and exists:
            raise PromoCodeAlreadyExistsError()
        if mode == 'activate' and not exists:
            raise PromoCodeNotFoundError()
        return code

    async def input(self):
        mode = await self.fsm.get_value('mode')
        self.guard(admin=mode == 'create')
        field = await self.fsm.get_value('field')
        raw = (self.message.text or '').strip()
        if field == 'code':
            value = await self.check_code(raw, mode)
        elif field == 'activation_cooldown_seconds':
            value = parse_positive_duration(raw)
        elif field in ('total_activation_limit', 'user_activation_limit'):
            try:
                value = int(raw)
                if not 1 <= value <= MAX_PROMOCODE_VALUE:
                    raise ValueError
            except ValueError:
                raise PromoCodeInputError(detail='введите целое число в допустимом диапазоне.') from None
        else:
            await self.reset()
            raise PromoCodeInputError(detail='повторите команду.')
        values = await self.fsm.get_value('values', {})
        values[field] = value
        await self.fsm.update_data(values=values)
        return await self.next_input()

    @staticmethod
    def validate_creation(values):
        try:
            body = QueryPromoCodeCreate(**values)
        except ValidationError:
            raise PromoCodeInputError(detail='проверьте параметры создания.') from None

        if not body.items and not body.buffs:
            raise PromoCodeInputError(detail='добавьте хотя бы один предмет или эффект.')
        limits = (body.total_activation_limit, body.user_activation_limit)
        valid_limits = all(
            isinstance(limit, int) and 1 <= limit <= MAX_PROMOCODE_VALUE
            for limit in limits
        )
        valid_cooldown = 0 <= body.activation_cooldown_seconds <= MAX_PROMOCODE_VALUE
        if not valid_limits or not valid_cooldown:
            raise PromoCodeInputError(detail='лимиты должны быть больше нуля, интервал — неотрицательным.')

    async def execute(self, mode, **values):
        self.guard(admin=mode == 'create')
        await self.check_code(values.get('code', ''), mode)
        if mode == 'create':
            self.validate_creation(values)
            data = await self.logic.create(**values)
            text = '✅ Промокод создан\n' + self.text.info(data)
        else:
            data = await self.logic.activate(values['code'])
            text = self.text.activated(data)
        from_menu = await self.fsm.get_value('from_menu', False)
        await self.reset()
        return await self.show(text, menu=from_menu)

    async def confirm(self):
        self.guard()
        if await self.fsm.get_state() != PromoCodeState.confirm.state:
            raise PromoCodeInputError(detail='повторите команду, эта кнопка устарела.')
        mode = await self.fsm.get_value('mode')
        values = await self.fsm.get_value('values', {})
        return await self.execute(mode, **values)
