from app.command_metadata import COMMAND_METADATA
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.shop import ShopService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.base import MenuCall
from app.tg.callback.shop import ShopBuyCall, ShopConfirmCall, ShopOfferCall, ShopPageCall, ShopDraftBackCall
from app.tg.fsm.state import ShopState
from app.tg.fsm.utils import ShopFSM
from app.tg.middlewares import ServiceMiddleware


shop_router = Router()
shop_router.message.middleware(ServiceMiddleware(ShopService))
shop_router.callback_query.middleware(ServiceMiddleware(ShopService))


@shop_router.message(Command('shop'))
@command(name='shop', description=COMMAND_METADATA['shop']['description'], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def shop_command(message: Message, service: ShopService):
    await service.show()


@shop_router.callback_query(MenuCall.filter(F.where == 'shop'))
async def shop_menu(callback: CallbackQuery, service: ShopService):
    await service.show()


@shop_router.callback_query(ShopPageCall.filter())
async def shop_page(callback: CallbackQuery, callback_data: ShopPageCall, service: ShopService):
    await service.show(callback_data.page)


@shop_router.callback_query(ShopBuyCall.filter())
async def shop_buy(callback: CallbackQuery, callback_data: ShopBuyCall, service: ShopService):
    await service.start_purchase(callback_data.token, callback_data.page)


async def is_shop_quantity_input(message: Message, state: FSMContext):
    return await ShopFSM(state).is_prompt_reply(message)


@shop_router.message(ShopState.quantity, F.text, ~F.text.startswith('/'), is_shop_quantity_input)
async def shop_quantity_input(message: Message, service: ShopService):
    await service.purchase_quantity_input()


@shop_router.callback_query(ShopConfirmCall.filter())
async def shop_confirm(callback: CallbackQuery, callback_data: ShopConfirmCall, service: ShopService):
    await service.confirm_purchase(callback_data.draft_id)


@shop_router.callback_query(ShopOfferCall.filter())
async def shop_offer(callback: CallbackQuery, callback_data: ShopOfferCall, service: ShopService):
    await service.offer(callback_data.token, callback_data.page)

@shop_router.callback_query(ShopDraftBackCall.filter())
async def shop_draft_back(callback: CallbackQuery, service: ShopService):
    await service.draft_back()
