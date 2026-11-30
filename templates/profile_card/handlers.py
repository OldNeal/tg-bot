from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.middlewares import ServiceMiddleware
from templates.profile_card.args import caption as caption_argument
from templates.profile_card.callback import ProfileCaptionCall
from templates.profile_card.fsm import ProfileCardState
from templates.profile_card.service import ProfileCardService

profile_card_router = Router(name='profile_card')
profile_card_router.message.filter(F.chat.type == ChatType.PRIVATE)
profile_card_router.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)
profile_card_router.message.middleware(ServiceMiddleware(ProfileCardService))
profile_card_router.callback_query.middleware(ServiceMiddleware(ProfileCardService))


@profile_card_router.message(Command('profile_card'))
@command(
    name='profile_card',
    description='Показать свою карточку профиля',
    arguments=[caption_argument],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def show_card(message: Message, service: ProfileCardService, caption: str | None = None):
    await service.show(caption)


@profile_card_router.callback_query(ProfileCaptionCall.filter())
async def ask_caption(callback: CallbackQuery, service: ProfileCardService):
    await service.ask_caption()
    await callback.answer()


@profile_card_router.message(ProfileCardState.caption, F.text, ~F.text.startswith('/'))
async def enter_caption(message: Message, service: ProfileCardService):
    await service.enter_caption(message.text)
