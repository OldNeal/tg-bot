from html import escape
from json import dumps
from typing import Literal
from uuid import uuid4

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, MessageOriginUser
from redis.exceptions import LockError

from app.exception.base import PermissionError
from app.exception.items import (
    ItemCommandStateError,
    ItemCommandValueError,
    ItemLetterTextError,
    ItemTransferCommandError,
    ItemTransferInputError,
    ItemTransferQuantityError,
    ItemTransferRecipientError,
    ItemTransferHiddenRecipientError,
    ItemTransferSelectionError,
    ItemUseArgumentError,
    ItemUseSelectionError,
    ItemUseUnavailableError,
)
from app.logic.items import ItemLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.items import ItemIKB
from app.tg.callback.items import ItemUseChoiceCall, ItemUseStepCall, UnifiedUseCall
from app.tg.fsm.state import ItemState
from app.tg.fsm.utils import ItemFSM
from app.tg.settings import coerce_setting_input
from app.tg.text.items import ItemText
from app.tg.text.main import MainText
from app.tg.user_search import USER_SEARCH_FIELDS, parse_user_search
from app.validate.core import AnswerUserBody
from app.validate.item_action import ItemActionDraft, action_token, instance_options, item_actions
from app.validate.item_quantity import MAX_ITEM_VALUE, parse_item_quantity


MAX_TELEGRAM_ID = (1 << 52) - 1


class ItemService(BaseService):
    logic_class: type[ItemLogic] = ItemLogic
    logic: ItemLogic
    text_class: type[ItemText] = ItemText
    text: type[ItemText]
    ikb_class: type[ItemIKB] = ItemIKB
    IKB: ItemIKB
    fsm_class: type[ItemFSM] = ItemFSM
    fsm: ItemFSM

    @staticmethod
    def _validate_item_context(item_id: int, source: str, page: int):
        if item_id <= 0 or source not in ('inventory', 'items') or page < 0:
            raise ItemCommandValueError()

    async def inventory(self, page: int = 0):
        data = await self.logic.inventory(page=page)
        return await self.answer([
            AnswerBody(
                text=self.text.inventory(data),
                data=data,
                reply_markup=self.IKB.inventory(data),
            )
        ])

    async def items(self, page: int = 0):
        data = await self.logic.items(page=page)
        return await self.answer([
            AnswerBody(
                text=self.text.items(data),
                data=data,
                reply_markup=self.IKB.items(data),
            )
        ])

    async def item_info(
        self,
        item_id: int,
        source: str,
        page: int,
        owned_quantity: int | None = None
    ):
        self._validate_item_context(item_id, source, page)
        await self.fsm.set_state()
        await self.fsm.clear_this_state()
        item = await self.logic.item_info(item_id, source=source)
        return await self.answer([
            AnswerBody(
                text=self.text.item_info(item),
                data=item,
                reply_markup=self.IKB.item_info(
                    item=item,
                    source=source,
                    page=page,
                    is_admin=self.tg_id_in_admins,
                    owned_quantity=owned_quantity,
                ),
            )
        ])

    async def start_quantity_input(
        self,
        item_id: int,
        action: Literal['give', 'take'],
        source: str,
        page: int,
        owned_quantity: int | None = None,
    ):
        if not self.tg_id_in_admins:
            raise PermissionError()
        self._validate_item_context(item_id, source, page)
        if action not in ('give', 'take'):
            raise ItemCommandValueError()
        item = await self.logic.item_info(item_id, source=source)
        await self.fsm.clear_this_state()
        await self.fsm.update_data(
            item_id=item_id,
            action=action,
            source=source,
            page=page,
            owned_quantity=owned_quantity,
        )
        await self.fsm.set_state(ItemState.quantity)
        messages = await self.answer([
            AnswerBody(
                text=self.text.enter_quantity(action, item),
                reply_markup=self.IKB.draft_back(),
            )
        ])
        await self.fsm.save_message(messages[0].chat.id, messages[0].message_id)
        return messages

    async def draft_back(self):
        if (
            await self.fsm.get_state() not in (ItemState.quantity.state, ItemState.transfer.state, ItemState.transfer_quantity.state)
            or await self.fsm.get_message() != (self.chat.id, self.message.message_id)
        ):
            raise ItemCommandStateError()
        item_id = await self.fsm.get_value('item_id')
        source = await self.fsm.get_value('source')
        page = await self.fsm.get_value('page')
        owned_quantity = await self.fsm.get_value('owned_quantity')
        return await self.item_info(item_id, source, page, owned_quantity)

    async def change_item_quantity_input(self):
        try:
            quantity = int((self.message.text or '').strip())
        except ValueError:
            raise ItemCommandValueError() from None
        if quantity <= 0:
            raise ItemCommandValueError()

        item_id = await self.fsm.get_value('item_id')
        action = await self.fsm.get_value('action')
        source = await self.fsm.get_value('source')
        page = await self.fsm.get_value('page')
        owned_quantity = await self.fsm.get_value('owned_quantity')
        if (
            not isinstance(item_id, int)
            or action not in ('give', 'take')
            or source not in ('inventory', 'items')
            or not isinstance(page, int)
            or page < 0
        ):
            await self.fsm.set_state()
            raise ItemCommandValueError()
        prompt_message = await self.fsm.get_message()
        if not prompt_message[0] or not prompt_message[1]:
            await self.fsm.set_state()
            await self.fsm.clear_this_state()
            raise ItemCommandStateError()
        self.logic.redact_kwargs(is_admin=True)
        data = await self.logic.change_item(
            action=action,
            item_id=item_id,
            quantity=quantity,
            purpose_user_id=self.user_id,
        )
        await self.fsm.set_state()
        await self.fsm.clear_this_state()
        if owned_quantity is not None and source == 'inventory':
            delta = quantity if action == 'give' else -quantity
            owned_quantity = max(0, owned_quantity + delta)
        await self.answer([
            AnswerBody(
                text=self.text.item_changed(data, action, quantity),
                data=data,
                reply_markup=self.IKB.quantity_cancel(
                    item_id=item_id,
                    source=source,
                    page=page,
                    owned_quantity=owned_quantity,
                ),
            )
        ])
        await self.bot.delete_message(*prompt_message)

    async def start_transfer_selection(self, recipient_tg_id: int | None, page: int = 0):
        data = await self.logic.inventory(page=page)
        messages = await self.answer([
            AnswerBody(
                text=self.text.transfer_selection(data, recipient_tg_id),
                reply_markup=self.IKB.transfer_selection(data),
            )
        ])
        await self.fsm.clear_this_state()
        await self.fsm.update_data(recipient_tg_id=recipient_tg_id)
        await self.fsm.save_message(self.chat.id, messages[0].message_id)
        await self.fsm.set_state(ItemState.transfer_select)

    async def _transfer_selection_recipient(self):
        if (
            await self.fsm.get_state() != ItemState.transfer_select.state
            or await self.fsm.get_message() != (self.chat.id, self.message.message_id)
        ):
            raise ItemTransferSelectionError()
        return await self.fsm.get_value('recipient_tg_id')

    async def transfer_selection_page(self, page: int):
        recipient_tg_id = await self._transfer_selection_recipient()
        await self.start_transfer_selection(recipient_tg_id, page=page)

    async def select_transfer_item(self, item_id: int, page: int):
        recipient_tg_id = await self._transfer_selection_recipient()
        await self.start_transfer(item_id, page, recipient_tg_id)

    async def start_transfer(
        self, item_id: int, page: int, recipient_tg_id: int | None = None,
    ):
        self._validate_item_context(item_id, 'inventory', page)
        item = await self.logic.item_info(item_id, source='inventory')
        if not item.quantity or not (item.parameters.transferable and item.parameters.player_transfer_allowed):
            return await self.item_info(item_id, 'inventory', page)
        messages = await self.answer([
            AnswerBody(
                text=self.text.enter_transfer(),
                reply_markup=self.IKB.draft_back(),
            )
        ])
        await self.fsm.clear_this_state()
        await self.fsm.update_data(item_id=item_id, page=page, recipient_tg_id=recipient_tg_id, source='inventory')
        await self.fsm.save_message(self.chat.id, messages[0].message_id)
        await self.fsm.set_state(ItemState.transfer_quantity if recipient_tg_id is None else ItemState.transfer)

    def _unified_keyboard(self, choices):
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=label[:60], callback_data=UnifiedUseCall(choice=choice, tg_id=self.tg_id).pack())]
            for choice, label in choices
        ])

    async def unified_use(self, page: int = 0):
        actions = [action for action in await self.logic.list_actions() if action.source != 'item']
        page = max(0, min(page, max(0, (len(actions) - 1) // 8)))
        choices = [(index, ('' if action.available else '🔒 ') + action.name)
                   for index, action in enumerate(actions) if page * 8 <= index < (page + 1) * 8]
        if page:
            choices.append((-10 - (page - 1), '⬅️ Предыдущая страница'))
        if (page + 1) * 8 < len(actions):
            choices.append((-10 - (page + 1), '➡️ Следующая страница'))
        choices.append((-1, '🎒 Предметы'))
        [prompt] = await self.answer([AnswerBody(
            text='✨ <b>Действия</b>\n\nВыберите действие или откройте предметы.', reply_markup=self._unified_keyboard(choices),
        )])
        await self.fsm.clear_this_state()
        await self.fsm.update_data(unified_actions=[action.model_dump(mode='json') for action in actions])
        await self.fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.fsm.set_state(ItemState.unified_select)

    async def unified_choice(self, choice: int):
        state = await self.fsm.get_state()
        if await self.fsm.get_message() != (self.chat.id, self.message.message_id):
            raise ItemUseSelectionError()
        if choice == -2:
            return await self.unified_use()
        if choice <= -10 and state == ItemState.unified_select.state:
            return await self.unified_use(-10 - choice)
        if choice == -1 and state == ItemState.unified_select.state:
            return await self.use_selection()
        if choice == -3 and state == ItemState.unified_confirm.state:
            return await self._execute_unified()
        actions = await self.fsm.get_value('unified_actions') or []
        if state != ItemState.unified_select.state or not 0 <= choice < len(actions):
            raise ItemUseSelectionError()
        action = actions[choice]
        description = escape(action['description'][:1000])
        if not action['available']:
            reason = escape(action.get('reason') or 'Действие недоступно')
            text = f"🔒 <b>{escape(action['name'])}</b>\n{description}\n\n{reason}"
            [prompt] = await self.answer([AnswerBody(text=text, reply_markup=self._unified_keyboard([(-2, '↩️ К действиям')]))])
            await self.fsm.save_message(prompt.chat.id, prompt.message_id)
            return
        await self.fsm.update_data(unified_action=action, unified_request_id=uuid4().hex)
        if action.get('min_points') is not None:
            text = f"<b>{escape(action['name'])}</b>\n{description}"
            if action.get('price') is not None:
                text += f"\n\n⚡ Стоимость за очко: {action['price']} очков активности."
            if action['min_points'] == 0:
                text += '\n\nСколько очков активности потратить? Введите 0 для просмотра прогресса.'
            else:
                text += '\n\nСколько очков безумия снять?'
            [prompt] = await self.answer([AnswerBody(text=text, reply_markup=self._unified_keyboard([(-2, '↩️ К действиям')]))])
            await self.fsm.save_message(prompt.chat.id, prompt.message_id)
            await self.fsm.set_state(ItemState.unified_points)
        else:
            await self._confirm_unified(None)

    async def unified_points(self):
        action = await self.fsm.get_value('unified_action')
        raw = (self.message.text or '').strip()
        if not action or len(raw) > 10 or not raw.isascii() or not raw.isdecimal():
            raise ItemUseArgumentError(reason='Введите целое число очков.')
        points = int(raw)
        if points < action['min_points'] or points > MAX_ITEM_VALUE:
            raise ItemUseArgumentError(reason='Количество очков вне допустимого диапазона.')
        await self._confirm_unified(points)

    async def _confirm_unified(self, points):
        action = await self.fsm.get_value('unified_action')
        text = f"✨ <b>{escape(action['name'])}</b>\n\nПроверьте параметры действия."
        if points is None:
            text += f"\n{escape(action['description'][:1000])}"
            text += f"\nСтоимость применения: {action['price']} очк. активности"
        elif points == 0:
            text += '\nПосмотреть прогресс без расхода очков.'
        elif action['min_points'] == 0:
            text += f'\nПотратить {points} очк. активности на изучение.'
        else:
            text += f"\nСнять до {points} очк. безумия. Расход — до {points * action['price']} очк. активности."
        [prompt] = await self.answer([AnswerBody(text=text, reply_markup=self._unified_keyboard([(-3, '✅ Подтвердить'), (-2, '↩️ К действиям')]))])
        await self.fsm.update_data(unified_points=points)
        await self.fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.fsm.set_state(ItemState.unified_confirm)

    async def _execute_unified(self):
        prompt_id = self.message.message_id
        try:
            async with self.store.item.lock_action(self.bot.id, self.chat.id, prompt_id):
                if (await self.fsm.get_state() != ItemState.unified_confirm.state
                    or await self.fsm.get_message() != (self.chat.id, prompt_id)):
                    return
                action = await self.fsm.get_value('unified_action')
                request_id = await self.fsm.get_value('unified_request_id')
                result = await self.logic.execute_action(action['code'], await self.fsm.get_value('unified_points'), request_id)
                from app.tg.text.beyonder import BeyonderText
                from app.core import schemas
                data = result.result
                if isinstance(data, schemas.AnswerMeditation):
                    text = BeyonderText.meditation_result(data)
                elif isinstance(data, schemas.AnswerAbilityBuff):
                    text = f'✅ Способность применена. Потрачено: {data.spent}. Осталось очков активности: {data.activity_points}.'
                elif isinstance(data, schemas.AnswerStudyMethodAction):
                    text = BeyonderText.method_action_studied(data)
                else:
                    text = f"✅ Действие «{escape(action['name'])}» выполнено."
                await self.fsm.set_state()
                await self.fsm.clear_this_state()
                new_prompt = await self._update_transfer_prompt(text, 0, 0, prompt_id, self._unified_keyboard([(-2, '↩️ К действиям')]))
                await self.fsm.save_message(self.chat.id, new_prompt)
        except LockError:
            return

    async def _check_use_selection(self):
        if (
            await self.fsm.get_state() != ItemState.use_select.state
            or await self.fsm.get_message() != (self.chat.id, self.message.message_id)
        ):
            raise ItemUseSelectionError()

    async def use_selection(self, page: int = 0, *, from_selection: bool = False):
        if page < 0:
            raise ItemUseSelectionError()
        if from_selection:
            await self._check_use_selection()
        data = await self.logic.inventory(page=page)
        items = [item for item in data.items
                 if item.parameters.usable and (item.quantity or 0) > 0 and item_actions(item.actions)]
        if from_selection:
            await self._check_use_selection()
        markup = self.IKB.use_selection(items, data.page)
        [prompt] = await self.answer([AnswerBody(
            text=self.text.use_selection(data.page, has_items=bool(items)),
            reply_markup=markup,
        )])
        await self.fsm.clear_this_state()
        await self.fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.fsm.set_state(ItemState.use_select)

    async def start_action(
        self, item_id: int, page: int, token: str | None = None, *, from_selection: bool = False,
        instance_page: int = 0,
    ):
        if from_selection:
            await self._check_use_selection()
        self._validate_item_context(item_id, 'inventory', page)
        item = await self.logic.item_info(item_id, source='inventory')
        stacks = [stack for stack in item.stacks or [] if stack.quantity > 0]
        actions = item_actions(item.actions)
        if not item.parameters.usable or not stacks or not actions:
            raise ItemUseUnavailableError()
        if from_selection:
            await self._check_use_selection()

        if token is None and len(actions) > 1:
            [prompt] = await self.answer([AnswerBody(
                text=self.text.use_actions(item),
                reply_markup=self.IKB.use_actions(item_id, page, actions),
            )])
            await self.fsm.save_message(prompt.chat.id, prompt.message_id)
            return

        matches = [tag for tag in actions if token is None or action_token(tag) == token]
        if not item.parameters.stackable and len(stacks) > 1:
            if len(matches) == 1:
                options = instance_options(stacks, actions, matches[0])
                [prompt] = await self.answer([AnswerBody(
                    text='Выберите экземпляр предмета.',
                    reply_markup=self.IKB.use_instances(item_id, page, options, action_token(matches[0]), instance_page),
                )])
                await self.fsm.save_message(prompt.chat.id, prompt.message_id)
                return
            selected = [(tag, stack) for tag in actions for stack in stacks
                        if action_token(f'{tag}:{stack.id}') == token]
            if len(selected) != 1:
                raise ItemUseUnavailableError()
            tag, stack = selected[0]
            matches, stacks = [tag], [stack]
        if len(matches) != 1:
            raise ItemUseUnavailableError()
        [tag] = matches
        draft = ItemActionDraft(id=uuid4().hex, action=tag, stack_id=stacks[0].id, metadata=actions[tag])
        maximum = min(MAX_ITEM_VALUE, max(stack.quantity for stack in stacks)) if draft.metadata.allow_multiple else 1
        if maximum > 1:
            [prompt] = await self.answer([AnswerBody(
                text=self.text.action_quantity(item, maximum, is_reply=self.chat.type != ChatType.PRIVATE),
                reply_markup=self.IKB.quantity_cancel(item_id, 'inventory', page),
            )])
            await self.fsm.clear_this_state()
            await self.fsm.update_data(item_id=item_id, page=page, action_draft=draft.dump())
            await self.fsm.save_message(prompt.chat.id, prompt.message_id)
            await self.fsm.set_state(ItemState.action_quantity)
            return

        text, markup = self._action_prompt(draft, item_id, page)
        [prompt] = await self.answer([AnswerBody(text=text, reply_markup=markup)])
        await self.fsm.clear_this_state()
        await self.fsm.update_data(item_id=item_id, page=page)
        await self._save_action_step(draft, prompt.message_id)

    async def action_quantity_input(self):
        if await self.fsm.get_state() != ItemState.action_quantity.state:
            return
        draft = await self._get_action_draft()
        if draft is None:
            raise ItemUseUnavailableError()
        item_id, _, _ = await self._transfer_context()
        item = await self.logic.item_info(item_id, source='inventory')
        stacks = [stack for stack in item.stacks or [] if stack.quantity > 0]
        if not stacks:
            raise ItemUseUnavailableError()
        maximum = min(MAX_ITEM_VALUE, max(stack.quantity for stack in stacks)) if draft.metadata.allow_multiple else 1
        quantity = parse_item_quantity(self.message.text or '', maximum)
        stack = next(stack for stack in stacks if stack.quantity >= quantity)
        updated = draft.model_copy(update={'id': uuid4().hex, 'stack_id': stack.id, 'quantity': quantity})
        await self._advance_action(draft, updated)

    def _action_prompt(
        self, draft: ItemActionDraft, item_id: int, page: int,
        *, users: dict[int, AnswerUserBody] | None = None,
    ):
        argument = draft.next_argument
        step = ItemUseStepCall(draft_id=draft.id, step=draft.step, tg_id=self.tg_id)
        if argument is None:
            return self.text.action_confirmation(draft, users or {}), self.IKB.action_confirmation(item_id, page, step)
        text = self.text.action_prompt(
            draft.metadata, argument, step=draft.step + 1, is_reply=self.chat.type != ChatType.PRIVATE,
        )
        if argument[1].is_user:
            markup = self.IKB.transfer_recipient_fields(item_id, page, skip=None if argument[1].required else step)
        else:
            parameter = argument[1]
            button = None if parameter.required else ('Пропустить', step)
            choices = [
                (label, ItemUseChoiceCall(draft_id=draft.id, step=draft.step, tg_id=self.tg_id, option=index))
                for index, (label, _) in enumerate(parameter.options()[:20])
            ]
            markup = self.IKB.action_prompt(item_id, page, button=button, choices=choices)
        return text, markup

    async def _save_action_step(self, draft: ItemActionDraft, prompt_id: int):
        argument = draft.next_argument
        await self.fsm.save_message(self.chat.id, prompt_id)
        await self.fsm.update_data(
            action_draft=draft.dump(), quantity=draft.quantity, recipient_field='choose',
            thread_id=self.message.message_thread_id, recipient_criteria=None, recipient_users=[],
        )
        if argument is None:
            state = ItemState.action_confirm
        else:
            state = ItemState.transfer_recipient if argument[1].is_user else ItemState.action_input
        await self.fsm.set_state(state)

    async def _get_action_draft(self) -> ItemActionDraft | None:
        data = await self.fsm.get_value('action_draft')
        return ItemActionDraft.model_validate(data) if data else None

    async def action_text_input(self):
        draft = await self._get_action_draft()
        argument = draft.next_argument if draft else None
        if argument is None or argument[1].is_user:
            raise ItemUseUnavailableError()
        key, parameter = argument
        try:
            value = coerce_setting_input((self.message.text or '').strip(), parameter)
            if parameter.required and isinstance(value, str) and not value:
                raise ValueError('Введите значение.')
        except ValueError as error:
            raise ItemUseArgumentError(reason=str(error)) from None
        await self._set_action_argument(draft, key, value)

    async def _set_action_argument(self, draft: ItemActionDraft, key: str, value):
        parameter = draft.metadata.arguments[key]
        options = parameter.options()
        if (options or parameter.allowed_values is not None) and not any(
            type(value) is type(option) and value == option for _, option in options
        ):
            raise ItemUseArgumentError(reason='Выберите одно из допустимых значений.')
        try:
            dumps(value, allow_nan=False)
            updated = ItemActionDraft.model_validate(draft.dump() | {'values': draft.values | {key: value}})
        except (ValueError, TypeError):
            raise ItemUseArgumentError(reason='Введите корректное значение.') from None
        await self._advance_action(draft, updated)

    async def _check_action_step(self, draft_id: str, step: int) -> ItemActionDraft:
        draft = await self._get_action_draft()
        if (
            draft is None or draft.id != draft_id or draft.step != step
            or await self.fsm.get_message() != (self.chat.id, self.message.message_id)
        ):
            raise ItemUseUnavailableError()
        return draft

    async def action_choice(self, draft_id: str, step: int, option: int):
        draft = await self._check_action_step(draft_id, step)
        argument = draft.next_argument
        if argument is None or argument[1].is_user:
            raise ItemUseUnavailableError()
        key, parameter = argument
        options = parameter.options()
        if not 0 <= option < len(options):
            raise ItemUseUnavailableError()
        await self._set_action_argument(draft, key, options[option][1])

    async def action_step(self, draft_id: str, step: int):
        draft = await self._check_action_step(draft_id, step)
        argument = draft.next_argument
        updated = draft
        if argument is not None:
            key, parameter = argument
            if parameter.required:
                raise ItemUseUnavailableError()
            updated = draft.model_copy(update={'skipped': [*draft.skipped, key]})
        confirm = argument is None and await self.fsm.get_state() == ItemState.action_confirm.state
        await self._advance_action(draft, updated, confirm=confirm)

    async def _action_users(self, draft: ItemActionDraft) -> dict[int, AnswerUserBody]:
        user_ids = dict.fromkeys(
            value for key, value in draft.values.items()
            if draft.metadata.arguments[key].is_user and isinstance(value, int)
        )
        return {user_id: (await self.logic.info(user_id=user_id)).user for user_id in user_ids}

    async def _advance_action(self, previous: ItemActionDraft, draft: ItemActionDraft, *, confirm: bool = False):
        item_id, page, prompt_id = await self._transfer_context()
        try:
            async with self.store.item.lock_action(self.bot.id, self.chat.id, prompt_id):
                current = await self._get_action_draft()
                if current != previous or await self.fsm.get_message() != (self.chat.id, prompt_id):
                    return
                if not confirm:
                    users = await self._action_users(draft) if draft.next_argument is None else {}
                    if await self._get_action_draft() != current:
                        return
                    text, markup = self._action_prompt(draft, item_id, page, users=users)
                    prompt_id = await self._update_transfer_prompt(text, item_id, page, prompt_id, markup)
                    await self._save_action_step(draft, prompt_id)
                    return
                if await self.fsm.get_state() != ItemState.action_confirm.state:
                    return
                if not draft.metadata.allow_multiple and draft.quantity != 1:
                    raise ItemUseUnavailableError()
                arguments = {
                    key: value for key, value in draft.values.items()
                    if draft.metadata.arguments[key].location == 'arguments'
                }
                recipient = next((
                    value for key, value in draft.values.items()
                    if draft.metadata.arguments[key].location == 'body'
                ), None)
                data = await self.logic.use(
                    item_id, draft.stack_id, arguments,
                    recipient if isinstance(recipient, int) else None, action=draft.action, quantity=draft.quantity, request_id=draft.id,
                )
                if await self._get_action_draft() != current:
                    return
                await self.fsm.set_state()
                await self.fsm.clear_this_state()
                await self._update_transfer_prompt(
                    self.text.action_done(draft.metadata, data, draft.quantity), item_id, page, prompt_id,
                )
        except LockError:
            return

    async def letter_text_input(self):
        text = (self.message.text or '').strip()
        minimum = await self.fsm.get_value('letter_min_length', 1)
        maximum = await self.fsm.get_value('letter_max_length', 4000)
        if not minimum <= len(text) <= maximum:
            raise ItemLetterTextError(minimum=minimum, maximum=maximum)
        await self._ask_transfer_recipient(1, letter_text=text)

    async def transfer_input(self):
        values = (self.message.text or '').split()
        recipient_tg_id = await self.fsm.get_value('recipient_tg_id')
        if recipient_tg_id is None:
            if len(values) not in (1, 2):
                raise ItemTransferInputError()
            try:
                recipient_tg_id = int(values.pop(0))
            except ValueError:
                raise ItemTransferInputError() from None
            if not 0 < recipient_tg_id <= MAX_TELEGRAM_ID:
                raise ItemTransferInputError()
            values = values or ['1']

        quantity = self._parse_transfer_quantity(values)
        await self._finish_transfer(quantity, recipient_tg_id)

    @staticmethod
    def _parse_transfer_quantity(values: list[str]) -> int:
        if len(values) != 1:
            raise ItemTransferQuantityError()
        try:
            quantity = int(values[0])
        except ValueError:
            raise ItemTransferQuantityError() from None
        if not 0 < quantity <= MAX_ITEM_VALUE:
            raise ItemTransferQuantityError()
        return quantity

    async def transfer_quantity_input(self):
        quantity = self._parse_transfer_quantity((self.message.text or '').split())
        await self._ask_transfer_recipient(quantity)

    async def _ask_transfer_recipient(self, quantity: int, letter_text: str | None = None):
        item_id, page, prompt_id = await self._transfer_context()
        prompt_id = await self._update_transfer_prompt(
            self.text.transfer_recipient_fields(quantity, is_letter=letter_text is not None),
            item_id, page, prompt_id,
            self.IKB.transfer_recipient_fields(item_id, page),
        )
        await self.fsm.save_message(self.chat.id, prompt_id)
        await self.fsm.update_data(
            quantity=quantity, thread_id=self.message.message_thread_id, recipient_field='choose',
            letter_text=letter_text,
        )
        await self.fsm.set_state(ItemState.transfer_recipient)

    async def _check_transfer_recipient_callback(self):
        if (
            await self.fsm.get_state() != ItemState.transfer_recipient.state
            or await self.fsm.get_message() != (self.chat.id, self.message.message_id)
        ):
            raise ItemTransferSelectionError()

    async def transfer_recipient_field(self, field: str):
        await self._check_transfer_recipient_callback()
        item_id, page, prompt_id = await self._transfer_context()
        quantity = await self._transfer_recipient_quantity()
        draft = await self._get_action_draft()
        is_letter = await self.fsm.get_value('letter_text') is not None
        if field == 'choose':
            if draft is not None:
                text, markup = self._action_prompt(draft, item_id, page)
            else:
                text = self.text.transfer_recipient_fields(quantity, is_letter=is_letter)
                markup = self.IKB.transfer_recipient_fields(item_id, page)
        else:
            if field == 'message':
                text = (
                    self.text.action_user_message() if draft is not None
                    else self.text.transfer_recipient_message(quantity, is_letter=is_letter)
                )
            elif field in USER_SEARCH_FIELDS:
                text = MainText.users_search_input(field)
            else:
                raise ItemTransferSelectionError()
            if draft is not None:
                text = self.text.action_prompt(
                    draft.metadata, draft.next_argument,
                    step=draft.step + 1, is_reply=False, instruction=text,
                )
            markup = self.IKB.transfer_recipient_back(item_id, page)
        prompt_id = await self._update_transfer_prompt(text, item_id, page, prompt_id, markup)
        await self.fsm.save_message(self.chat.id, prompt_id)
        await self.fsm.update_data(recipient_field=field, recipient_criteria=None, recipient_users=[])

    async def _show_transfer_users(self, criteria: dict[str, int | str], search_page: int = 0):
        item_id, page, prompt_id = await self._transfer_context()
        data = await self.logic.users_search(page=search_page, **criteria)
        current_page = data.page.number if data.page else 0
        max_page = data.page.max if data.page else 1
        text = MainText.users_search_results(data.count, current_page, max_page)
        draft = await self._get_action_draft()
        if data.users:
            text += '\nВыберите пользователя.' if draft is not None else '\nВыберите получателя.'
        if draft is not None:
            text = self.text.action_prompt(
                draft.metadata, draft.next_argument,
                step=draft.step + 1, is_reply=False, instruction=text,
            )
        prompt_id = await self._update_transfer_prompt(
            text, item_id, page, prompt_id, self.IKB.transfer_users(data, item_id, page),
        )
        await self.fsm.save_message(self.chat.id, prompt_id)
        await self.fsm.update_data(
            recipient_field='results', recipient_criteria=criteria,
            recipient_users=[user.user_id for user in data.users],
        )

    async def transfer_users_page(self, page: int):
        await self._check_transfer_recipient_callback()
        criteria = await self.fsm.get_value('recipient_criteria')
        if not criteria or page < 0:
            raise ItemTransferSelectionError()
        await self._show_transfer_users(criteria, search_page=page)

    async def select_transfer_recipient(self, user_id: int):
        await self._check_transfer_recipient_callback()
        if user_id not in await self.fsm.get_value('recipient_users', []):
            raise ItemTransferSelectionError()
        quantity = await self._transfer_recipient_quantity()
        await self._finish_transfer(quantity, purpose_user_id=user_id)

    async def _transfer_recipient_quantity(self) -> int:
        quantity = await self.fsm.get_value('quantity')
        if quantity is None:
            raise ItemCommandStateError()
        return quantity

    async def transfer_recipient_input(self):
        field = await self.fsm.get_value('recipient_field')
        if field in USER_SEARCH_FIELDS:
            criteria = parse_user_search(field, self.message.text)
            return await self._show_transfer_users(criteria)
        if field not in (None, 'message'):
            raise ItemTransferSelectionError()
        reply = self.message.reply_to_message
        chat_id, prompt_id = await self.fsm.get_message()
        origin = self.message.forward_origin
        if origin is not None:
            if not isinstance(origin, MessageOriginUser):
                raise ItemTransferHiddenRecipientError()
            user = origin.sender_user
            if user.is_bot:
                raise ItemTransferRecipientError()
            recipient_tg_id = user.id
        elif reply is not None and (chat_id, prompt_id) != (self.chat.id, reply.message_id):
            user = reply.from_user if reply.sender_chat is None else None
            if user is None or user.is_bot:
                raise ItemTransferRecipientError()
            recipient_tg_id = user.id
        elif field is None:
            try:
                recipient_tg_id = int((self.message.text or '').strip())
            except ValueError:
                raise ItemTransferRecipientError() from None
        else:
            raise ItemTransferRecipientError()
        if not 0 < recipient_tg_id <= MAX_TELEGRAM_ID:
            raise ItemTransferRecipientError()
        quantity = await self._transfer_recipient_quantity()
        await self._finish_transfer(quantity, recipient_tg_id)

    async def _transfer_context(self):
        item_id = await self.fsm.get_value('item_id')
        page = await self.fsm.get_value('page')
        chat_id, prompt_id = await self.fsm.get_message()
        if item_id is None or page is None or chat_id != self.chat.id or prompt_id is None:
            await self.fsm.set_state()
            await self.fsm.clear_this_state()
            raise ItemCommandStateError()
        return item_id, page, prompt_id

    async def _finish_transfer(
        self, quantity: int, recipient_tg_id: int | None = None, *, purpose_user_id: int | None = None,
    ):
        draft = await self._get_action_draft()
        if draft is not None:
            argument = draft.next_argument
            if argument is None or not argument[1].is_user:
                raise ItemUseUnavailableError()
            if purpose_user_id is None:
                purpose_user_id = await self.logic.get_user_id(recipient_tg_id)
            updated = draft.model_copy(update={'values': draft.values | {argument[0]: purpose_user_id}})
            return await self._advance_action(draft, updated)
        is_letter = await self.fsm.get_value('letter_text') is not None
        draft_id = await self.fsm.get_value('letter_draft_id') if is_letter else None
        item_id, page, prompt_id = await self._transfer_context()
        if is_letter:
            return await self._finish_letter(
                item_id, page, prompt_id, recipient_tg_id, purpose_user_id, draft_id=draft_id,
            )
        data = await self.logic.transfer(
            item_id, quantity, recipient_tg_id, purpose_user_id=purpose_user_id,
        )
        await self.fsm.set_state()
        await self.fsm.clear_this_state()
        await self._update_transfer_prompt(self.text.item_transferred(data, quantity), item_id, page, prompt_id)

    async def _finish_letter(
        self, item_id: int, page: int, prompt_id: int,
        recipient_tg_id: int | None, purpose_user_id: int | None, *, draft_id: str | None,
    ):
        try:
            async with self.store.item.lock_action(self.bot.id, self.chat.id, prompt_id):
                if not await self._is_current_letter(draft_id, prompt_id):
                    return
                text = await self.fsm.get_value('letter_text')
                stack_id = await self.fsm.get_value('letter_stack_id')
                if text is None or stack_id is None:
                    raise ItemCommandStateError()
                if purpose_user_id is None:
                    purpose_user_id = await self.logic.get_user_id(recipient_tg_id)
                item = await self.logic.item_info(item_id, source='inventory')
                action = item_actions(item.actions).get('send_notification')
                if action is None:
                    raise ItemUseUnavailableError()
                draft = ItemActionDraft(
                    id=uuid4().hex, action='send_notification', stack_id=stack_id, metadata=action,
                    values={'text': text, 'purpose_user_id': purpose_user_id},
                )
                users = await self._action_users(draft)
                if not await self._is_current_letter(draft_id, prompt_id):
                    return
                text, markup = self._action_prompt(draft, item_id, page, users=users)
                prompt_id = await self._update_transfer_prompt(text, item_id, page, prompt_id, markup)
                await self._save_action_step(draft, prompt_id)
        except LockError:
            return

    async def _is_current_letter(self, draft_id: str | None, prompt_id: int) -> bool:
        return (
            await self.fsm.get_state() == ItemState.transfer_recipient.state
            and await self.fsm.get_message() == (self.chat.id, prompt_id)
            and await self.fsm.get_value('letter_draft_id') == draft_id
        )

    async def _update_transfer_prompt(
        self, text: str, item_id: int, page: int, prompt_id: int,
        markup: InlineKeyboardMarkup | None = None,
    ) -> int:
        if markup is None:
            markup = self.IKB.quantity_cancel(item_id, 'inventory', page)
        try:
            await self.bot.edit_message_text(text, chat_id=self.chat.id, message_id=prompt_id, reply_markup=markup)
        except TelegramBadRequest:
            messages = await self.answer([AnswerBody(text=text, reply_markup=markup, edit_message=False)])
            return messages[0].message_id
        return prompt_id

    async def transfer(self, item_id: int, recipient_tg_id: int, quantity: int | None = None):
        quantity = 1 if quantity is None else quantity
        if not (0 < item_id <= MAX_ITEM_VALUE and 0 < quantity <= MAX_ITEM_VALUE):
            raise ItemCommandValueError()
        if not 0 < recipient_tg_id <= MAX_TELEGRAM_ID:
            raise ItemTransferCommandError()
        data = await self.logic.transfer(item_id, quantity, recipient_tg_id)
        if await self.fsm.get_state() in (
            ItemState.transfer_select.state, ItemState.transfer.state,
            ItemState.transfer_quantity.state, ItemState.transfer_recipient.state,
        ):
            await self.fsm.set_state()
            await self.fsm.clear_this_state()
        return await self.answer([AnswerBody(text=self.text.item_transferred(data, quantity), data=data)])

    async def change_item(
        self,
        action: Literal['give', 'take'],
        item_id: int,
        quantity: int | None = None,
        purpose_tg_id: int | None = None,
    ):
        if not self.is_admin:
            raise PermissionError()
        quantity = 1 if quantity is None else quantity
        if item_id <= 0 or quantity <= 0:
            raise ItemCommandValueError()

        data = await self.logic.change_item(
            action=action,
            item_id=item_id,
            quantity=quantity,
            purpose_tg_id=purpose_tg_id,
        )
        return await self.answer([
            AnswerBody(text=self.text.item_changed(data, action, quantity), data=data)
        ])
