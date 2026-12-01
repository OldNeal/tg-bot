from aiogram.exceptions import TelegramBadRequest

from app.service.base import AnswerBody, BaseService
from templates.profile_card.buttons import ProfileCardIKB
from templates.profile_card.errors import ProfileCaptionError
from templates.profile_card.fsm import ProfileCardFSM, ProfileCardState
from templates.profile_card.logic import ProfileCardLogic
from templates.profile_card.text import ProfileCardText

MAX_CAPTION_LENGTH = 100


class ProfileCardService(BaseService):
    logic_class = ProfileCardLogic
    logic: ProfileCardLogic
    text_class = ProfileCardText
    text: type[ProfileCardText]
    ikb_class = ProfileCardIKB
    IKB: ProfileCardIKB
    fsm_class = ProfileCardFSM
    fsm: ProfileCardFSM

    async def show(self, caption: str | None = None):
        if caption is not None:
            caption = caption.strip()
            if not 1 <= len(caption) <= MAX_CAPTION_LENGTH:
                raise ProfileCaptionError(limit=MAX_CAPTION_LENGTH)
        card = await self.logic.own_card()
        return await self.answer([
            AnswerBody(
                text=self.text.card(card, caption),
                data=card,
                reply_markup=self.IKB.card(),
                is_rich_text=await self.use_rich_message(card),
            )
        ])

    async def ask_caption(self):
        [prompt] = await self.answer([AnswerBody(text=self.text.caption_prompt())])
        await self.fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.fsm.set_state(ProfileCardState.caption)

    async def enter_caption(self, caption: str):
        chat_id, message_id = await self.fsm.get_message()
        await self.show(caption)
        await self.fsm.clear_this_state()
        await self.fsm.set_state()
        if chat_id is not None and message_id is not None:
            try:
                await self.bot.delete_message(chat_id, message_id)
            except TelegramBadRequest as error:
                if 'message to delete not found' not in error.message.lower():
                    raise
