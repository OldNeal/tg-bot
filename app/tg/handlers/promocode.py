from app.command_metadata import COMMAND_METADATA
from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.promocode import PromoCodeService
from app.service.main import MainService
from app.exception.promocode import PromoCodePrivateChatError
from app.tg.fsm.state import PromoCodeState
from app.tg.args import promocode as promo_args
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.promocode import PromoCodeCall, PromoRewardCall
from app.tg.middlewares import ServiceMiddleware, PrivateChatMiddleware
from app.tg.deep.base import PromoCodeDeep


promocode_router = Router()
promocode_router.message.middleware(ServiceMiddleware(PromoCodeService))
promocode_router.callback_query.middleware(ServiceMiddleware(PromoCodeService))
promocode_router.message.middleware(PrivateChatMiddleware(PromoCodePrivateChatError))
promocode_router.callback_query.middleware(PrivateChatMiddleware(PromoCodePrivateChatError))


@promocode_router.message(CommandStart(deep_link=True), PromoCodeDeep.filter())
async def promo_deep(message: Message, service: PromoCodeService, message_id=None, chat_id=None):
    await service.listing()
    if message_id and chat_id:
        await service.bot.delete_message(chat_id, message_id)


@promocode_router.message(Command('promo_create', 'promocode_create'))
@command(name='promo_create', description=COMMAND_METADATA['promo_create']['description'], arguments=[
    promo_args.code,
    promo_args.total_activation_limit,
    promo_args.user_activation_limit,
    promo_args.activation_cooldown,
], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def create_command(
    message: Message,
    service: PromoCodeService,
    code: str | None = None,
    total_activation_limit: int | None = None,
    user_activation_limit: int | None = None,
    activation_cooldown_seconds: int | None = None,
):
    values = {
        'code': code,
        'total_activation_limit': total_activation_limit,
        'user_activation_limit': user_activation_limit,
        'activation_cooldown_seconds': activation_cooldown_seconds,
    }
    return await service.start('create', **values)


@promocode_router.message(Command('promo_list', 'promocodes'))
@command(name='promo_list', description=COMMAND_METADATA['promo_list']['description'], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def list_command(message: Message, service: PromoCodeService):
    await service.listing()


@promocode_router.message(Command('promo', 'promocode'))
@command(name='promo', description=COMMAND_METADATA['promo']['description'], arguments=[promo_args.code], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def activate_command(message: Message, service: PromoCodeService, code=None):
    if code is None:
        return await service.start('activate')
    return await service.execute('activate', code=code)


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'inventory'))
async def inventory_page_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.check_reward_state()
    await service.inventory(callback_data.page)


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'pick'))
async def select_reward_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.select_reward(callback_data.item_id, callback_data.page)


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'done'))
async def finish_rewards_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.finish_rewards()


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'remove'))
async def remove_reward_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.remove_reward(callback_data.item_id, callback_data.page)


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'list'))
async def list_page_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.listing(callback_data.page)


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'activate'))
async def activate_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.start('activate')


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'activate_menu'))
async def activate_from_menu_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.start('activate', from_menu=True)


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'menu'))
async def back_to_menu_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    service.guard()
    await service.reset()
    menu_service = MainService(
        user=service.user, chat=service.chat, message=service.message,
        state=service.state, callback=callback, user_id=service.user_id,
        request_id=service.logic.request_id,
    )
    await menu_service.menu()


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'confirm'))
async def confirm_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.confirm()


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'no_cooldown'))
async def no_cooldown_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.skip_cooldown()


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'cancel'))
async def cancel_call(
    callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService,
):
    await service.cancel()


@promocode_router.message(PromoCodeState.input, F.chat.type == ChatType.PRIVATE, F.text, ~F.text.startswith('/'))
async def promo_input(message: Message, service: PromoCodeService):
    await service.input()


@promocode_router.message(PromoCodeState.quantity, F.chat.type == ChatType.PRIVATE, F.text, ~F.text.startswith('/'))
async def promo_quantity(message: Message, service: PromoCodeService):
    await service.quantity_input()

@promocode_router.callback_query(PromoRewardCall.filter())
async def reward_call(callback: CallbackQuery, callback_data: PromoRewardCall, service: PromoCodeService):
    await service.reward_action(callback_data.action, callback_data.reward_ref, callback_data.item_id)


@promocode_router.callback_query(PromoCodeCall.filter(F.action == 'buffs'))
async def buffs_call(callback: CallbackQuery, callback_data: PromoCodeCall, service: PromoCodeService):
    await service.buffs(callback_data.page)


@promocode_router.message(PromoCodeState.buff_input, F.chat.type == ChatType.PRIVATE, F.text, ~F.text.startswith('/'))
async def promo_buff_input(message: Message, service: PromoCodeService):
    await service.buff_input()
