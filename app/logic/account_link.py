from app.core.schemas import AccountLinkResponse
from app.logic.base import BaseLogic
from app.logic.utils import class_decor


@class_decor
class AccountLinkLogic(BaseLogic):
    async def create_discord_account_link(self, discord_id: int) -> AccountLinkResponse:
        response = await self.client.account_link_create(
            self.schemas.CreateAccountLink(discord_id=discord_id),
        )
        return response

    async def current_link(self) -> AccountLinkResponse | None:
        response = await self.client.account_link_current()
        return response.request

    async def link_status(self, request_id: str) -> AccountLinkResponse:
        return await self.client.account_link_status(request_id=request_id)

    async def close_link(self, request_id: str) -> AccountLinkResponse:
        return await self.client.account_link_close(request_id=request_id)

    async def confirm_link(self, request_id: str, code: str | None = None) -> AccountLinkResponse:
        response = await self.client.account_link_confirm_telegram(
            self.schemas.ConfirmTelegramAccountLink(accept_deletion=True, code=code),
            request_id=request_id,
        )
        return response

    async def get_code(self, request_id: str) -> str | None:
        return await self.store.account_link.get_code(self.tg_id, request_id)

    async def save_code(self, request_id: str, code: str) -> None:
        await self.store.account_link.save_code(self.tg_id, request_id, code)

    async def delete_code(self, request_id: str) -> None:
        await self.store.account_link.delete_code(self.tg_id, request_id)
