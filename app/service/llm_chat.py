from uuid import uuid4

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest
from clientele.api.exceptions import APIException
from httpx2 import HTTPError

from app.exception.base import CoreError, CoreTimeoutError
from app.logic.llm_chat import LLMChatLogic
from app.logic.llm_prompts import build_llm_question
from app.logic.llm_errors import is_llm_daily_limit
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.llm_chat import LLMChatIKB
from app.tg.fsm.state import LLMChatState
from app.tg.fsm.utils import LLMChatFSM
from app.tg.text.llm_chat import LLMChatText


class LLMChatService(BaseService):
    logic_class = LLMChatLogic
    text_class = LLMChatText
    fsm_class = LLMChatFSM
    ikb_class = LLMChatIKB

    async def start(self, question: str | None = None, *, silent_limit: bool = False):
        if question and silent_limit and await self.limit_exhausted():
            return
        await self.fsm.clear_this_state()
        await self.fsm.set_state(LLMChatState.waiting)
        if question:
            return await self.respond(question, silent_limit=silent_limit, check_limit=False)
        [prompt] = await self.answer([AnswerBody(
            text=self.text.prompt(group=self.chat.type != ChatType.PRIVATE),
            reply_markup=self.IKB.controls(),
            is_reply_answer=self.chat.type != ChatType.PRIVATE,
        )])
        await self.fsm.update_data(
            message_ids=[prompt.message_id],
            awaiting_question=True,
            prompt_thread_id=self.message.message_thread_id,
        )
        return [prompt]

    async def show_limit(self):
        limit = await self.logic.limit()
        return await self.answer([AnswerBody(
            text=self.text.limit(limit, group=self.chat.type != ChatType.PRIVATE),
            reply_markup=self.IKB.controls(),
        )])

    async def stop(self):
        await self.fsm.clear_this_state()
        await self.fsm.set_state()
        return await self.answer([AnswerBody(text=self.text.stopped())])

    async def limit_exhausted(self):
        limit = await self.logic.limit()
        return not limit.unlimited and limit.remaining is not None and limit.remaining <= 0

    async def respond(self, question: str, *, silent_limit: bool = False, check_limit: bool = True):
        if silent_limit and check_limit and await self.limit_exhausted():
            return
        question = question.strip()
        if not 1 <= len(question) <= 2000:
            return await self.answer([AnswerBody(text=self.text.invalid())])

        generation = uuid4().hex
        async def active():
            return (await self.fsm.get_state() == LLMChatState.generating.state
                    and await self.fsm.get_value('generation') == generation)
        thinking = None
        try:
            await self.fsm.update_data(generation=generation, awaiting_question=False)
            await self.fsm.set_state(LLMChatState.generating)
            [thinking] = await self.answer([AnswerBody(
                text=self.text.waiting(), edit_message=False,
                is_reply_answer=True,
            )])
            result = await self.logic.complete(build_llm_question(question, self.user, self.message))
            if not await active():
                try:
                    await self.bot.delete_message(chat_id=thinking.chat.id, message_id=thinking.message_id)
                except TelegramBadRequest:
                    pass
                return
            content = result.content
            text = self.text.response(content) if content.strip() else self.text.unavailable()
            await self.bot.edit_message_text(chat_id=thinking.chat.id, message_id=thinking.message_id, text=text)
            message_ids = await self.fsm.get_value('message_ids', [])
            await self.fsm.update_data(message_ids=(message_ids + [thinking.message_id])[-50:])
        except (HTTPError, CoreError, CoreTimeoutError, APIException) as error:
            if await active():
                if thinking is None:
                    raise
                if silent_limit and is_llm_daily_limit(error):
                    try:
                        await self.bot.delete_message(chat_id=thinking.chat.id, message_id=thinking.message_id)
                    except TelegramBadRequest:
                        pass
                    return
                await self.bot.edit_message_text(
                    chat_id=thinking.chat.id, message_id=thinking.message_id,
                    text=self.text.llm_daily_limit() if is_llm_daily_limit(error) else self.text.unavailable(),
                    reply_markup=self.IKB.controls() if is_llm_daily_limit(error) else None,
                )
        finally:
            if await active():
                await self.fsm.set_state(LLMChatState.waiting)
