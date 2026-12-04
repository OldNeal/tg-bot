from uuid import UUID

from aiogram.types import InlineKeyboardMarkup

from app.core.schemas import AccountLinkResponse
from app.tg.buttons.base import BotIKB
from app.tg.callback.account_link import LinkAction, LinkActionCall


class AccountLinkIKB(BotIKB):
    def actions(
        self, request_id: str, buttons: list[tuple[str, LinkAction]],
    ) -> InlineKeyboardMarkup | None:
        for label, action in buttons:
            self.builder.button(
                text=label,
                callback_data=LinkActionCall(tg_id=self.tg_id, action=action, request=UUID(request_id).hex),
            )
        return self.builder.adjust(1).as_markup() if buttons else None

    def status(self, link: AccountLinkResponse, *, active: bool, final: bool) -> InlineKeyboardMarkup | None:
        initiator = link.initiator_platform == 'telegram'
        buttons: list[tuple[str, LinkAction]] = []
        if final:
            buttons.append(('✅ Подтвердить удаление и завершить', LinkAction.FINISH))
        elif initiator and link.status == 'discord_confirmed':
            buttons.append(('🔑 Ввести код', LinkAction.CODE))
        elif not initiator and link.status == 'pending':
            buttons.append(('✅ Подтвердить удаление', LinkAction.ACCEPT))
        if active:
            buttons.append(('❌ Отменить' if initiator else '❌ Отклонить', LinkAction.CLOSE))
            buttons.append(('🔄 Обновить статус', LinkAction.SHOW))
        return self.actions(link.request_id, buttons)

    def invitation(self, request_id: str) -> InlineKeyboardMarkup | None:
        return self.actions(request_id, [
            ('✅ Подтвердить удаление', LinkAction.ACCEPT),
            ('❌ Отклонить', LinkAction.CLOSE),
        ])
