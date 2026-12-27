import re
import unicodedata

from aiogram import Bot, F, Router, flags
from aiogram.enums import ChatType
from aiogram.filters import BaseFilter, Command, CommandObject, StateFilter
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from app.tg.fsm.utils import LLMChatFSM

from app.service.llm_chat import LLMChatService
from app.tg.callback.llm_chat import LLMChatLimitCall, LLMChatStartCall, LLMChatStopCall
from app.tg.fsm.state import LLMChatState
from app.tg.middlewares import ServiceMiddleware


llm_chat_router = Router(name='llm_chat')
llm_chat_router.message.middleware(ServiceMiddleware(LLMChatService))
llm_chat_router.callback_query.middleware(ServiceMiddleware(LLMChatService))

LLM_MENTION = re.compile(r'(?<![\w@])(?:старый\s+нил|old\s+neal|@oldneal_bot)(?!\w)', re.IGNORECASE)


def mention_question(text: str) -> tuple[bool, str]:
    """Вернуть признак обращения и текст без имён бота."""
    if not LLM_MENTION.search(text):
        return False, ''
    question = LLM_MENTION.sub('', text).strip(' \t\r\n,.:;—–-')
    question = re.sub(r'[,\s]+([?!])', r'\1', question)
    meaningful = any(char.isalnum() or unicodedata.category(char).startswith('S') for char in question)
    return True, question if meaningful else ''


class LLMAddressFilter(BaseFilter):
    async def __call__(self, message: Message):
        if not message.text or message.text.startswith('/'):
            return False
        _, question = mention_question(message.text)
        return {'llm_question': question} if question else False


class NotBareLLMAddress(BaseFilter):
    async def __call__(self, message: Message):
        found, question = mention_question(message.text or '')
        return not found or bool(question)


class AwaitingQuestion(BaseFilter):
    async def __call__(self, message: Message, state: FSMContext):
        if message.chat.type == ChatType.PRIVATE:
            return True
        reply = message.reply_to_message
        if reply and not (message.is_topic_message and reply.message_id == message.message_thread_id):
            return False
        fsm = LLMChatFSM(state)
        return (await fsm.get_value('awaiting_question', False)
                and await fsm.get_value('prompt_thread_id') == message.message_thread_id)


class ReplyToThisBot(BaseFilter):
    async def __call__(self, message: Message, bot: Bot, state: FSMContext):
        reply = message.reply_to_message
        if not message.text or message.text.startswith('/') or not reply or not reply.from_user:
            return False
        found, question = mention_question(message.text)
        fsm = LLMChatFSM(state)
        message_ids = await fsm.get_value('message_ids', [])
        return (reply.from_user.id == bot.id and reply.message_id in message_ids
                and (not found or bool(question)))


@llm_chat_router.message(Command('ai'))
@flags.is_message_delete(False)
@flags.is_send_dowload_sticker(False)
async def llm_chat(message: Message, command: CommandObject, service: LLMChatService):
    await service.start(command.args)


@llm_chat_router.message(StateFilter(None, LLMChatState.waiting), LLMAddressFilter())
@flags.is_message_delete(False)
@flags.is_send_dowload_sticker(False)
async def llm_address(message: Message, service: LLMChatService, llm_question: str):
    await service.start(llm_question, silent_limit=True)


@llm_chat_router.message(LLMChatState.waiting, ReplyToThisBot())
@flags.is_message_delete(False)
@flags.is_send_dowload_sticker(False)
async def llm_reply(message: Message, service: LLMChatService):
    if await service.fsm.get_state() != LLMChatState.waiting.state:
        await service.start(message.text, silent_limit=True)
    else:
        await service.respond(message.text, silent_limit=True)


@llm_chat_router.message(LLMChatState.waiting, F.text, ~F.text.startswith('/'), NotBareLLMAddress(), AwaitingQuestion())
@flags.is_message_delete(False)
@flags.is_send_dowload_sticker(False)
async def llm_message(message: Message, service: LLMChatService):
    await service.respond(message.text)


@llm_chat_router.callback_query(LLMChatStopCall.filter())
async def llm_stop(callback: CallbackQuery, service: LLMChatService):
    await callback.answer()
    await service.stop()


@llm_chat_router.callback_query(LLMChatStartCall.filter())
async def llm_start_callback(callback: CallbackQuery, service: LLMChatService):
    await callback.answer()
    await service.start()


@llm_chat_router.callback_query(LLMChatLimitCall.filter())
async def llm_limit_callback(callback: CallbackQuery, service: LLMChatService):
    await callback.answer()
    await service.show_limit()
