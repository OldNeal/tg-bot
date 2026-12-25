from uuid import uuid4

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest
from clientele.api.exceptions import APIException
from httpx2 import HTTPError

from app.core.schemas import SettingGroupMetadata, SettingParametrMetadata, SettingTypeMetadata
from app.exception.base import CoreError, CoreTimeoutError
from app.service.base import BaseService, AnswerBody
from app.logic.main import MainLogic
from app.logic.llm_prompts import build_llm_question
from app.logic.llm_errors import is_llm_daily_limit
from app.tg.text.help import HelpText
from app.tg.buttons.help import HelpIKB
from app.tg.fsm.state import HelpState
from app.tg.fsm.utils import HelpFSM

class HelpService(BaseService):
    logic_class: type[MainLogic] = MainLogic
    logic: MainLogic
    text_class: type[HelpText] = HelpText
    text: type[HelpText]
    ikb_class: type[HelpIKB] = HelpIKB
    IKB: HelpIKB
    fsm_class = HelpFSM
    fsm: HelpFSM

    async def llm_start(self):
        if self.chat.type != ChatType.PRIVATE:
            return await self.go_private_chat()
        [prompt] = await self.answer([AnswerBody(text=self.text.llm_prompt(), reply_markup=self.IKB.llm_prompt())])
        await self.fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.fsm.set_state(HelpState.llm_question)

    async def llm_cancel(self):
        await self.fsm.clear_this_state()
        await self.fsm.set_state()
        return await self.main()

    async def llm_question(self, question: str):
        question = question.strip()
        if not 1 <= len(question) <= 2000:
            return await self.answer([AnswerBody(text=self.text.llm_invalid_question())])
        generation = uuid4().hex
        await self.fsm.update_data(generation=generation)
        [thinking] = await self.answer([AnswerBody(text=self.text.llm_waiting(), edit_message=False)])

        async def active():
            return (await self.fsm.get_state() == HelpState.llm_question.state
                    and await self.fsm.get_value('generation') == generation)

        async def discard_thinking():
            try:
                await self.bot.delete_message(chat_id=thinking.chat.id, message_id=thinking.message_id)
            except TelegramBadRequest:
                pass

        try:
            result = await self.logic.command_help_llm(build_llm_question(question, self.user, self.message))
            if not await active():
                await discard_thinking()
                return
            if not result.content.strip():
                return await self.bot.edit_message_text(
                    chat_id=thinking.chat.id, message_id=thinking.message_id, text=self.text.llm_unavailable(),
                )
        except (CoreError, CoreTimeoutError, HTTPError, APIException) as error:
            if not await active():
                await discard_thinking()
                return
            return await self.bot.edit_message_text(
                chat_id=thinking.chat.id, message_id=thinking.message_id,
                text=self.text.llm_daily_limit() if is_llm_daily_limit(error) else self.text.llm_unavailable(),
            )

        chat_id, message_id = await self.fsm.get_message()
        answer = await self.bot.edit_message_text(
            chat_id=thinking.chat.id, message_id=thinking.message_id,
            text=self.text.llm_response(result.content), reply_markup=self.IKB.llm_answer(),
        )
        if not await active():
            await discard_thinking()
            return
        await self.fsm.clear_this_state()
        await self.fsm.set_state()
        if chat_id is not None and message_id is not None:
            try:
                await self.bot.delete_message(chat_id, message_id)
            except TelegramBadRequest as error:
                if 'message to delete not found' not in error.message.lower():
                    raise
        return answer

    async def main(self):
        return await self.answer([
            AnswerBody(
                text=self.text.main(),
                reply_markup=self.IKB.main(),
            )
        ])

    async def cmds(self):
        private = self.chat.type == ChatType.PRIVATE
        return await self.answer([
            AnswerBody(
                text=self.text.cmds(private=private, admin=private and self.tg_id_in_admins),
                reply_markup=self.IKB.cmds(),
            )
        ])

    async def beyonder_sistem(self):
        data = await self.logic.beyonder_sistem_info()
        return await self.answer([
            AnswerBody(
                text=self.text.beyonder_sistem(data),
                data=data,
                reply_markup=self.IKB.beyonder_sistem(),
            )
        ])

    async def settings_help(self, setting_type: str | None = None, group_tag: str | None = None):
        data = await self.logic.settings_metadata()
        types = {
            tag: SettingTypeMetadata.model_validate(data.type_info[tag])
            for tag in data.types
        }
        if setting_type not in types:
            setting_type = next(iter(types), None)

        parameters = [
            SettingParametrMetadata.model_validate(parameter)
            for parameter in data.types.get(setting_type, {}).values()
            if not parameter['is_hidden']
        ]
        used_groups = {parameter.group for parameter in parameters}
        groups = {
            tag: SettingGroupMetadata.model_validate(group)
            for tag, group in data.groups.items()
            if tag in used_groups
        }
        if group_tag not in groups:
            group_tag = next(iter(groups), None)

        return await self.answer([
            AnswerBody(
                text=self.text.settings_help(
                    types.get(setting_type),
                    groups.get(group_tag),
                    [parameter for parameter in parameters if parameter.group == group_tag],
                ),
                reply_markup=self.IKB.settings_help(types, groups, setting_type, group_tag),
            )
        ])

    async def madness_help(self):
        return await self.answer([AnswerBody(text=self.text.madness(), reply_markup=self.IKB.cmds())])
