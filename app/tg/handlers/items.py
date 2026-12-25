from app.command_metadata import COMMAND_METADATA
from typing import Literal

from aiogram import F, Router, flags
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from telegram_click_aio.argument import Argument
from telegram_click_aio.decorator import command

from app.exception.items import ItemTransferCommandError
from app.service.items import MAX_TELEGRAM_ID, ItemService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.args import Optionals, Requireds
from app.tg.callback.base import MenuCall
from app.tg.callback.items import (
    UnifiedUseCall,
    ItemActionCall,
    ItemInfoCall,
    ItemDraftBackCall,
    ItemInventoryCall,
    ItemInventoryPageCall,
    ItemInstancePageCall,
    ItemQuantityCall,
    ItemTransferCall,
    ItemTransferFieldCall,
    ItemTransferUserCall,
    ItemTransferUsersPageCall,
    ItemTransferPageCall,
    ItemTransferSelectCall,
    ItemUseCall,
    ItemUseChoiceCall,
    ItemUsePageCall,
    ItemUseSelectCall,
    ItemUseSelectedActionCall,
    ItemUseStepCall,
    ItemsPageCall,
)
from app.tg.fsm.state import ItemState
from app.tg.fsm.utils import ItemFSM
from app.tg.middlewares import ServiceMiddleware
from app.tg.user_search import USER_SEARCH_FIELDS
from app.validate.item_action import action_token
from app.validate.item_quantity import MAX_ITEM_VALUE

items_router = Router()
items_router.message.middleware(ServiceMiddleware(ItemService))
items_router.callback_query.middleware(ServiceMiddleware(ItemService))


@items_router.message(Command('inventory'))
@command(
    name='inventory',
    description=COMMAND_METADATA['inventory']['description'],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def inventory_command(message: Message, service: ItemService):
    await service.inventory()


@items_router.message(Command('items'))
@command(
    name='items',
    description=COMMAND_METADATA['items']['description'],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def items_command(message: Message, service: ItemService):
    await service.items()


@items_router.message(Command('use'))
@command(
    name='use',
    description=COMMAND_METADATA['use']['description'],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def use_item_command(message: Message, service: ItemService):
    await service.unified_use()


@items_router.message(Command('transfer'))
@command(
    name='transfer',
    description=COMMAND_METADATA['transfer']['description'],
    arguments=[
        Argument(
            name=['recipient_tg_id', 'tg_id'], description='Telegram ID получателя',
            type=int, optional=True, validator=lambda value: 0 < value <= MAX_TELEGRAM_ID,
            example='123456789',
        ),
        Argument(
            name=['item_id', 'id'], description='ID предмета',
            type=int, optional=True, validator=lambda value: 0 < value <= MAX_ITEM_VALUE,
            example='1',
        ),
        Optionals.item_quantity,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def transfer_item_command(
    message: Message, service: ItemService, recipient_tg_id: int | None = None,
    item_id: int | None = None, quantity: int | None = None,
):
    if item_id is None and quantity is None:
        await service.start_transfer_selection(recipient_tg_id)
    elif item_id is not None and recipient_tg_id is not None:
        if quantity is None:
            await service.start_transfer(item_id, page=0, recipient_tg_id=recipient_tg_id)
        else:
            await service.transfer(item_id, recipient_tg_id, quantity)
    else:
        raise ItemTransferCommandError()


@items_router.message(Command('item'))
@command(
    name='item',
    description=COMMAND_METADATA['item']['description'],
    arguments=[
        Requireds.item_action,
        Requireds.item_id,
        Optionals.item_quantity,
        Optionals.tg_id,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def change_item_command(
    message: Message,
    service: ItemService,
    action: Literal['give', 'take'],
    item_id: int,
    quantity: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.change_item(
        action=action,
        item_id=item_id,
        quantity=quantity,
        purpose_tg_id=purpose_tg_id,
    )


@items_router.callback_query(ItemInventoryCall.filter())
async def inventory_call(
    callback: CallbackQuery,
    callback_data: ItemInventoryCall,
    service: ItemService,
):
    await service.inventory()


@items_router.callback_query(ItemInventoryPageCall.filter())
async def inventory_page_call(
    callback: CallbackQuery,
    callback_data: ItemInventoryPageCall,
    service: ItemService,
):
    await service.inventory(page=callback_data.page)


@items_router.callback_query(ItemsPageCall.filter())
async def items_page_call(
    callback: CallbackQuery,
    callback_data: ItemsPageCall,
    service: ItemService,
):
    await service.items(page=callback_data.page)


@items_router.callback_query(ItemInfoCall.filter())
async def item_info_call(
    callback: CallbackQuery,
    callback_data: ItemInfoCall,
    service: ItemService,
):
    await service.item_info(
        item_id=callback_data.item_id,
        source=callback_data.source,
        page=callback_data.page,
        owned_quantity=callback_data.owned_quantity,
    )


@items_router.callback_query(ItemQuantityCall.filter())
async def item_quantity_call(
    callback: CallbackQuery,
    callback_data: ItemQuantityCall,
    service: ItemService,
):
    await service.start_quantity_input(
        item_id=callback_data.item_id,
        action=callback_data.action,
        source=callback_data.source,
        page=callback_data.page,
        owned_quantity=callback_data.owned_quantity,
    )


@items_router.message(ItemState.quantity, F.text, ~F.text.startswith('/'))
async def item_quantity_input(
    message: Message,
    state: FSMContext,
    service: ItemService,
):
    await service.change_item_quantity_input()


@items_router.callback_query(ItemTransferCall.filter())
async def item_transfer_call(
    callback: CallbackQuery, callback_data: ItemTransferCall, service: ItemService,
):
    await service.start_transfer(callback_data.item_id, callback_data.page)


@items_router.callback_query(ItemActionCall.filter((F.action == 'letter') & (F.source == 'inventory')))
async def item_letter_call(
    callback: CallbackQuery, callback_data: ItemActionCall, service: ItemService,
):
    await service.start_action(callback_data.item_id, callback_data.page, action_token('send_notification'))
    await callback.answer()


@items_router.callback_query(ItemUseCall.filter())
async def item_use_call(callback: CallbackQuery, callback_data: ItemUseCall, service: ItemService):
    await service.start_action(callback_data.item_id, callback_data.page, callback_data.action_token)
    await callback.answer()


@items_router.callback_query(ItemUsePageCall.filter())
async def item_use_page_call(callback: CallbackQuery, callback_data: ItemUsePageCall, service: ItemService):
    await service.use_selection(page=callback_data.page, from_selection=True)
    await callback.answer()


@items_router.callback_query(ItemUseSelectCall.filter())
async def item_use_select_call(callback: CallbackQuery, callback_data: ItemUseSelectCall, service: ItemService):
    await service.start_action(callback_data.item_id, callback_data.page, from_selection=True)
    await callback.answer()


@items_router.callback_query(ItemInstancePageCall.filter())
async def item_instance_page(callback: CallbackQuery, callback_data: ItemInstancePageCall, service: ItemService):
    await service.start_action(
        callback_data.item_id, callback_data.page, callback_data.action_token,
        from_selection=True, instance_page=callback_data.instance_page,
    )
    await callback.answer()


@items_router.callback_query(ItemUseSelectedActionCall.filter())
async def item_use_selected_action_call(
    callback: CallbackQuery, callback_data: ItemUseSelectedActionCall, service: ItemService,
):
    await service.start_action(
        callback_data.item_id, callback_data.page, callback_data.action_token, from_selection=True,
    )
    await callback.answer()


@items_router.callback_query(ItemUseStepCall.filter())
async def item_use_step_call(callback: CallbackQuery, callback_data: ItemUseStepCall, service: ItemService):
    await service.action_step(callback_data.draft_id, callback_data.step)
    await callback.answer()


@items_router.callback_query(ItemUseChoiceCall.filter())
async def item_use_choice_call(callback: CallbackQuery, callback_data: ItemUseChoiceCall, service: ItemService):
    await service.action_choice(callback_data.draft_id, callback_data.step, callback_data.option)
    await callback.answer()


@items_router.callback_query(ItemTransferPageCall.filter())
async def item_transfer_page_call(
    callback: CallbackQuery, callback_data: ItemTransferPageCall, service: ItemService,
):
    await service.transfer_selection_page(callback_data.page)


@items_router.callback_query(ItemTransferSelectCall.filter())
async def item_transfer_select_call(
    callback: CallbackQuery, callback_data: ItemTransferSelectCall, service: ItemService,
):
    await service.select_transfer_item(callback_data.item_id, callback_data.page)


@items_router.callback_query(ItemTransferFieldCall.filter())
async def item_transfer_field_call(
    callback: CallbackQuery, callback_data: ItemTransferFieldCall, service: ItemService,
):
    await service.transfer_recipient_field(callback_data.field)
    await callback.answer()


@items_router.callback_query(ItemTransferUsersPageCall.filter())
async def item_transfer_users_page_call(
    callback: CallbackQuery, callback_data: ItemTransferUsersPageCall, service: ItemService,
):
    await service.transfer_users_page(callback_data.page)
    await callback.answer()


@items_router.callback_query(ItemTransferUserCall.filter())
async def item_transfer_user_call(
    callback: CallbackQuery, callback_data: ItemTransferUserCall, service: ItemService,
):
    await service.select_transfer_recipient(callback_data.user_id)
    await callback.answer()


async def is_transfer_input(message: Message, state: FSMContext):
    if message.chat.type == ChatType.PRIVATE:
        return True
    if message.reply_to_message is None:
        return False
    chat_id, message_id = await ItemFSM(state).get_message()
    return chat_id == message.chat.id and message_id == message.reply_to_message.message_id


@items_router.message(ItemState.transfer, F.text, ~F.text.startswith('/'), is_transfer_input)
async def item_transfer_input(message: Message, service: ItemService):
    await service.transfer_input()


@items_router.message(ItemState.transfer_quantity, F.text, ~F.text.startswith('/'), is_transfer_input)
async def item_transfer_quantity_input(message: Message, service: ItemService):
    await service.transfer_quantity_input()


async def is_action_quantity_input(message: Message, state: FSMContext):
    return await ItemFSM(state).is_prompt_reply(message)


@items_router.message(ItemState.action_quantity, F.text, ~F.text.startswith('/'), is_action_quantity_input)
async def item_action_quantity_input(message: Message, service: ItemService):
    await service.action_quantity_input()


@items_router.message(ItemState.letter_text, F.text, ~F.text.startswith('/'), is_transfer_input)
@flags.is_logging(False)
async def item_letter_text(message: Message, service: ItemService):
    await service.letter_text_input()


@items_router.message(ItemState.action_input, F.text, ~F.text.startswith('/'), is_transfer_input)
@flags.is_logging(False)
async def item_action_input(message: Message, service: ItemService):
    await service.action_text_input()


async def is_transfer_recipient_input(message: Message, state: FSMContext):
    if (message.text or '').startswith('/') and message.forward_origin is None:
        return False
    fsm = ItemFSM(state)
    chat_id, prompt_id = await fsm.get_message()
    if chat_id != message.chat.id or await fsm.get_value('thread_id') != message.message_thread_id:
        return False
    field = await fsm.get_value('recipient_field')
    if field in USER_SEARCH_FIELDS:
        return bool(message.text) and (
            message.chat.type == ChatType.PRIVATE
            or (message.reply_to_message is not None and message.reply_to_message.message_id == prompt_id)
        )
    if field == 'message':
        return message.forward_origin is not None or (
            message.reply_to_message is not None and message.reply_to_message.message_id != prompt_id
        )
    if field is not None:
        return False
    if message.chat.type == ChatType.PRIVATE or message.forward_origin is not None:
        return True
    return message.reply_to_message is not None


@items_router.message(ItemState.transfer_recipient, is_transfer_recipient_input)
async def item_transfer_recipient_input(message: Message, service: ItemService):
    await service.transfer_recipient_input()


@items_router.callback_query(MenuCall.filter(F.where == 'items'))
async def items_menu_call(
    callback: CallbackQuery,
    callback_data: MenuCall,
    service: ItemService,
):
    await service.items()

@items_router.callback_query(ItemDraftBackCall.filter())
async def item_draft_back_call(callback: CallbackQuery, service: ItemService):
    await service.draft_back()


@items_router.callback_query(UnifiedUseCall.filter())
async def unified_use_call(callback: CallbackQuery, callback_data: UnifiedUseCall, service: ItemService):
    await service.unified_choice(callback_data.choice)
    await callback.answer()


@items_router.message(ItemState.unified_points, F.text, ~F.text.startswith('/'), is_transfer_input)
async def unified_points_input(message: Message, service: ItemService):
    await service.unified_points()
