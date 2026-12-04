from typing import Literal

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup, MessageOriginUser

from app.exception.base import PermissionError
from app.exception.items import (
    ItemCommandStateError,
    ItemCommandValueError,
    ItemTransferCommandError,
    ItemTransferInputError,
    ItemTransferQuantityError,
    ItemTransferRecipientError,
    ItemTransferHiddenRecipientError,
    ItemTransferSelectionError,
)
from app.logic.items import ItemLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.items import ItemIKB
from app.tg.fsm.state import ItemState
from app.tg.fsm.utils import ItemFSM
from app.tg.text.items import ItemText
from app.tg.text.main import MainText
from app.tg.user_search import USER_SEARCH_FIELDS, parse_user_search


MAX_ITEM_VALUE = 2_147_483_647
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
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.enter_quantity(action, item),
                reply_markup=self.IKB.quantity_cancel(item_id, source, page, owned_quantity),
            )
        ])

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
        if not item.quantity:
            return await self.item_info(item_id, 'inventory', page)
        messages = await self.answer([
            AnswerBody(
                text=self.text.enter_transfer(),
                reply_markup=self.IKB.quantity_cancel(item_id, 'inventory', page),
            )
        ])
        await self.fsm.clear_this_state()
        await self.fsm.update_data(item_id=item_id, page=page, recipient_tg_id=recipient_tg_id)
        await self.fsm.save_message(self.chat.id, messages[0].message_id)
        await self.fsm.set_state(ItemState.transfer_quantity if recipient_tg_id is None else ItemState.transfer)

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
        item_id, page, prompt_id = await self._transfer_context()
        prompt_id = await self._update_transfer_prompt(
            self.text.transfer_recipient_fields(quantity), item_id, page, prompt_id,
            self.IKB.transfer_recipient_fields(item_id, page),
        )
        await self.fsm.save_message(self.chat.id, prompt_id)
        await self.fsm.update_data(
            quantity=quantity, thread_id=self.message.message_thread_id, recipient_field='choose',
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
        if field == 'choose':
            text = self.text.transfer_recipient_fields(quantity)
            markup = self.IKB.transfer_recipient_fields(item_id, page)
        else:
            if field == 'message':
                text = self.text.transfer_recipient_message(quantity)
            elif field in USER_SEARCH_FIELDS:
                text = MainText.users_search_input(field)
                if self.chat.type != ChatType.PRIVATE:
                    text += '\nОтветьте на это сообщение.'
            else:
                raise ItemTransferSelectionError()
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
        if data.users:
            text += '\nВыберите получателя.'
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
        item_id, page, prompt_id = await self._transfer_context()
        data = await self.logic.transfer(
            item_id, quantity, recipient_tg_id, purpose_user_id=purpose_user_id,
        )
        await self.fsm.set_state()
        await self.fsm.clear_this_state()
        await self._update_transfer_prompt(self.text.item_transferred(data, quantity), item_id, page, prompt_id)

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
