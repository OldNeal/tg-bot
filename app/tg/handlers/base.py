from aiogram.types import Message, CallbackQuery
from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext

from config import settings, bot
from app.exception.args import DurationFormatError
from app.service.base import BaseService
from app.tg.args.func import parse_positive_duration
from app.tg.handlers.main import main_router
from app.tg.handlers.help import help_router
from app.tg.text.base import BaseText
from app.tg.text.utils import TextHTML
from app.tg.callback.base import CancelCall, MessageDeleteCall
from app.tg.buttons.text import TextKeyboardMarkup, TextKeyboardButton
from app.tg.middlewares import ServiceMiddleware
from app.validate.tg import AnswerBody

import asyncio

base_router = Router()
command_router = Router()
command_router.message.middleware(ServiceMiddleware(BaseService))
base_router.callback_query.middleware(ServiceMiddleware(BaseService))
base_router.include_routers(command_router, main_router, help_router)

@command_router.message(Command('chat_id'))
@command_router.message(Command('topic_id'))
async def cmd(message: Message, service: BaseService):
    answers = [AnswerBody(text=f'Chat id: {message.chat.id}')]
    if message.is_topic_message:
        answers.append(AnswerBody(text=f'\nTopic id: {message.message_thread_id}'))
    await service.answer(answers)


@command_router.message(Command('duration'))
async def duration_command(message: Message, command: CommandObject, service: BaseService):
    try:
        seconds = parse_positive_duration(command.args or '')
    except DurationFormatError as error:
        reason = error.args[0] if error.args else error.msg
        text = BaseText.duration_error(reason)
    else:
        text = BaseText.duration_info(seconds)
    await service.answer([AnswerBody(text=text)])


@command_router.message(Command('cancel'))
async def cmd(state: FSMContext, service: BaseService):
    await state.set_state()
    await service.answer([AnswerBody(text='✅ Отмена произошла успешно')])

@command_router.message(Command('emodzi'))
@command_router.message(Command('emoji'))
async def cmd(message: Message, service: BaseService):
    text = []
    if message.entities:
        for entity in message.entities:
            if entity.type == "custom_emoji":
                custom_emoji_id = entity.custom_emoji_id
                text.append(f"ID эмодзи: {TextHTML(custom_emoji_id).code()}, эмодзи {TextHTML('🃏').custom_emoji(f'{custom_emoji_id}')}")
        await service.answer([AnswerBody(text='\n'.join(text))])

@command_router.message(Command("shutdown"))
async def cmd(message: Message, service: BaseService):
    if message.from_user.id != settings.owner:
        return
    
    await service.answer([AnswerBody(text='🛑 Бот останавливается...')])
    await bot.session.close()        
    asyncio.get_running_loop().stop()

@command_router.message(Command('rich'))
async def cmd(service: BaseService):
    is_rich = await service.use_rich_message()
    text = TextHTML.example() if is_rich else 'Статьи отключены в настройках аккаунта'
    await service.answer([AnswerBody(text=text, is_rich_text=is_rich)])

@command_router.message(Command('test'))
async def cmd(service: BaseService):
    text = TextHTML('Кнопка') + TextKeyboardMarkup([TextKeyboardButton(text='Первая', url=settings.docs_url)]).as_makrup() + TextHTML('Текст после кнопки')
    is_rich = await service.use_rich_message()
    if not is_rich:
        text = TextHTML(TextHTML(text).strip_html()).escape()
    await service.answer([AnswerBody(text=text, is_rich_text=is_rich, is_ephemeral=True)])

@base_router.callback_query(CancelCall.filter())     
async def call(
    callback: CallbackQuery,
    callback_data: CancelCall,
    state: FSMContext,
    service: BaseService,
):
    text_state = await state.get_state()
    if text_state:
        await state.set_state()
        text = '✅ Отмена произошла успешно'
    else:
        text = '❗ Вы уже ввели значение'
    await service.answer([AnswerBody(text=text, is_rich_text=await service.use_rich_message())])

@base_router.callback_query(MessageDeleteCall.filter())     
async def call(callback: CallbackQuery, callback_data: MessageDeleteCall):
    await callback.message.delete()
    if callback_data.text:
        await callback.answer(callback_data.text, show_alert=True)
