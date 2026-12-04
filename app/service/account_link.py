from aiogram.enums import ChatType
from aiogram.exceptions import TelegramBadRequest

from app.core.schemas import AccountLinkResponse
from app.logic.account_link import AccountLinkLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.account_link import AccountLinkIKB
from app.tg.callback.account_link import LinkAction
from app.tg.fsm.state import AccountLinkState, MainState
from app.tg.fsm.utils import AccountLinkFSM, MainFSM
from app.tg.text.account_link import AccountLinkText


ACTIVE_STATUSES = frozenset({'delivering', 'pending', 'discord_confirmed', 'telegram_confirmed'})


class AccountLinkService(BaseService):
    logic_class = AccountLinkLogic
    logic: AccountLinkLogic
    text_class = AccountLinkText
    text: type[AccountLinkText]
    ikb_class = AccountLinkIKB
    IKB: AccountLinkIKB
    fsm_class = AccountLinkFSM
    fsm: AccountLinkFSM

    async def start_discord_link(self, discord_id: str | None = None):
        if self.chat.type != ChatType.PRIVATE:
            return await self.answer([AnswerBody(text=self.text.PRIVATE_CHAT)])
        if discord_id:
            return await self.create_discord_link(discord_id)
        current = await self.logic.current_link()
        if current and current.status in ACTIVE_STATUSES:
            return await self.show_link(current)
        if current:
            await self.show_link(current)
        await self.answer([AnswerBody(text=self.text.ASK_DISCORD_ID, edit_message=False)])
        await self.fsm.clear_this_state()
        await self.fsm.set_state(AccountLinkState.discord_id)

    async def create_discord_link(self, raw_discord_id: str | None):
        if self.chat.type != ChatType.PRIVATE:
            return await self.answer([AnswerBody(text=self.text.PRIVATE_CHAT)])
        try:
            discord_id = int((raw_discord_id or '').strip())
            if not 0 < discord_id < 2**63:
                raise ValueError
        except ValueError:
            return await self.answer([AnswerBody(text=self.text.INVALID_DISCORD_ID)])
        link = await self.logic.create_discord_account_link(discord_id)
        await self.show_link(link)
        await self.fsm.clear_this_state()
        await self.fsm.set_state()

    async def show_link(self, link: AccountLinkResponse, *, final: bool = False):
        try:
            return await self.answer([
                AnswerBody(
                    text=self.text.status(link),
                    reply_markup=self.IKB.status(link, active=link.status in ACTIVE_STATUSES, final=final),
                ),
            ])
        except TelegramBadRequest as error:
            if self.callback is None or 'message is not modified' not in error.message.lower():
                raise

    @staticmethod
    def can_enter_code(link: AccountLinkResponse) -> bool:
        return link.initiator_platform == 'telegram' and link.status == 'discord_confirmed'

    async def link_action(self, action: LinkAction, request_id: str):
        if self.chat.type != ChatType.PRIVATE:
            return
        link = await self.logic.link_status(request_id)
        if action == LinkAction.ACCEPT and link.initiator_platform == 'discord' and link.status == 'pending':
            link = await self.logic.confirm_link(request_id)
        elif action == LinkAction.CLOSE and link.status in ACTIVE_STATUSES:
            link = await self.logic.close_link(request_id)
        elif action == LinkAction.CODE and self.can_enter_code(link):
            await self.answer([AnswerBody(text=self.text.ASK_CODE, edit_message=False)])
            await self.fsm.update_data(link_request=request_id)
            await self.fsm.set_state(AccountLinkState.code)
            return
        elif action == LinkAction.FINISH and self.can_enter_code(link):
            code = await self.logic.get_code(request_id)
            if not code:
                await self.answer([AnswerBody(text=self.text.EXPIRED_CODE, edit_message=False)])
                return await self.show_link(link)
            link = await self.logic.confirm_link(request_id, code)
            await self.logic.delete_code(request_id)
        return await self.show_link(link)

    async def enter_link_code(self, code: str):
        if self.chat.type != ChatType.PRIVATE:
            return
        if not (len(code) == 8 and code.isascii() and code.isdecimal()):
            return await self.answer([AnswerBody(text=self.text.INVALID_CODE)])
        request_id = await self.fsm.get_value('link_request')
        if request_id is None and await self.fsm.get_state() == MainState.link_code.state:
            request_id = await MainFSM(self.state).get_value('link_request')
        if request_id is None:
            await self.answer([AnswerBody(text=self.text.EXPIRED_CODE)])
        else:
            link = await self.logic.link_status(request_id)
            ready = self.can_enter_code(link)
            if ready:
                await self.logic.save_code(request_id, code)
            await self.show_link(link, final=ready)
        if await self.fsm.get_state() == MainState.link_code.state:
            await MainFSM(self.state).remove_value('link_request')
        await self.fsm.clear_this_state()
        await self.fsm.set_state()
