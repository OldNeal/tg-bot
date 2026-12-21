from uuid import uuid4

from aiogram.enums import ChatType
from redis.exceptions import LockError

from app.core.schemas import ShopOffer
from app.logic.shop import ShopLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.shop import ShopIKB
from app.tg.fsm.state import ShopState
from app.tg.fsm.utils import ShopFSM
from app.tg.text.shop import ShopText
from app.validate.item_quantity import MAX_ITEM_VALUE, parse_item_quantity
from app.validate.shop import offer_token, price_token


OFFER_CHANGED = '⚠️ Предложение изменилось. Проверьте цену ещё раз.'


class ShopService(BaseService):
    logic_class: type[ShopLogic] = ShopLogic
    logic: ShopLogic
    text_class: type[ShopText] = ShopText
    text: type[ShopText]
    ikb_class: type[ShopIKB] = ShopIKB
    IKB: ShopIKB
    fsm_class: type[ShopFSM] = ShopFSM
    fsm: ShopFSM

    async def show(self, page: int = 0, notice: str | None = None):
        await self._cancel_purchase()
        data = await self.logic.offers_page(page)
        page, page_count, visible = data.page, data.pages, data.offers
        text = self.text.catalog(data.count, page, page_count)
        if notice:
            text = f'{notice}\n\n{text}'
        return await self.answer([AnswerBody(
            text=text,
            reply_markup=self.IKB.catalog(visible, page, page_count),
        )])

    async def offer(self, token: str, page: int):
        await self._cancel_purchase()
        offers = (await self.logic.offers_page(page)).offers
        matches = [offer for offer in offers if offer_token(offer.code) == token]
        if len(matches) != 1:
            return await self.show(page, '⚠️ Предложение изменилось или больше недоступно.')
        offer = matches[0]
        return await self.answer([AnswerBody(
            text=self.text.offer(offer),
            reply_markup=self.IKB.offer(offer, page),
        )])

    async def draft_back(self):
        if (
            await self.fsm.get_state() not in (ShopState.quantity.state, ShopState.confirm.state)
            or await self.fsm.get_message() != (self.chat.id, self.message.message_id)
        ):
            return await self.callback.answer('Выберите товар заново в магазине.', show_alert=True)
        token = await self.fsm.get_value('offer_token')
        page = await self.fsm.get_value('page')
        if token is None or page is None:
            return await self.callback.answer('Выберите товар заново в магазине.', show_alert=True)
        return await self.offer(token, page)

    async def _cancel_purchase(self):
        if await self.fsm.get_state() not in (ShopState.quantity.state, ShopState.confirm.state):
            return
        if self.callback and await self.fsm.get_message() != (self.chat.id, self.message.message_id):
            return
        await self.fsm.set_state()
        await self.fsm.clear_this_state()

    async def _find_price(self, token: str, page: int) -> tuple[ShopOffer, str] | None:
        offers = (await self.logic.offers_page(page)).offers
        matches = [(offer, price) for offer in offers for price, items in offer.prices.items()
                   if not offer.availability.blocked_by and price_token(offer, price, items) == token]
        return matches[0] if len(matches) == 1 else None

    @staticmethod
    def _purchase_limit(offer: ShopOffer) -> int:
        return min((MAX_ITEM_VALUE if offer.parameters.allow_multiple else 1, *offer.availability.remaining.values()))

    async def start_purchase(self, token: str, page: int):
        match = await self._find_price(token, page)
        if match is None:
            return await self.show(page, OFFER_CHANGED)
        offer, price = match
        maximum = self._purchase_limit(offer)
        if maximum < 1:
            return await self.show(page, OFFER_CHANGED)
        draft_id = uuid4().hex
        [prompt] = await self.answer([AnswerBody(
            text=(self.text.purchase_confirmation(offer, price, 1) if maximum == 1 else
                  self.text.purchase_quantity(offer, price, maximum, is_reply=self.chat.type != ChatType.PRIVATE)),
            reply_markup=self.IKB.purchase(draft_id if maximum == 1 else None),
        )])
        await self.fsm.clear_this_state()
        await self.fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.fsm.update_data(token=token, offer_token=offer_token(offer.code), page=page, draft_id=draft_id,
                                   quantity=1 if maximum == 1 else None)
        await self.fsm.set_state(ShopState.confirm if maximum == 1 else ShopState.quantity)

    async def purchase_quantity_input(self):
        chat_id, prompt_id = await self.fsm.get_message()
        if chat_id != self.chat.id or prompt_id is None:
            return
        try:
            async with self.store.item.lock_action(self.bot.id, chat_id, prompt_id):
                if (
                    await self.fsm.get_state() != ShopState.quantity.state
                    or await self.fsm.get_message() != (chat_id, prompt_id)
                    or not await self.fsm.is_prompt_reply(self.message)
                ):
                    return
                token = await self.fsm.get_value('token')
                page = await self.fsm.get_value('page')
                draft_id = await self.fsm.get_value('draft_id')
                match = await self._find_price(token, page)
                if await self.fsm.get_value('draft_id') != draft_id:
                    return
                if match is None:
                    await self.bot.edit_message_text(
                        OFFER_CHANGED, chat_id=chat_id, message_id=prompt_id,
                        reply_markup=self.IKB.back_to_catalog(page),
                    )
                    if await self.fsm.get_value('draft_id') == draft_id:
                        await self._cancel_purchase()
                    return
                offer, price = match
                quantity = parse_item_quantity(self.message.text or '', self._purchase_limit(offer))
                await self.bot.edit_message_text(
                    self.text.purchase_confirmation(offer, price, quantity), chat_id=chat_id, message_id=prompt_id,
                    reply_markup=self.IKB.purchase(draft_id),
                )
                if await self.fsm.get_value('draft_id') == draft_id:
                    await self.fsm.update_data(quantity=quantity)
                    await self.fsm.set_state(ShopState.confirm)
        except LockError:
            return

    async def confirm_purchase(self, draft_id: str):
        prompt = (self.chat.id, self.message.message_id)
        try:
            async with self.store.item.lock_action(self.bot.id, *prompt):
                if not await self._is_current_purchase(draft_id, prompt):
                    return await self.callback.answer('Выберите товар заново в магазине.', show_alert=True)
                token = await self.fsm.get_value('token')
                page = await self.fsm.get_value('page')
                quantity = await self.fsm.get_value('quantity')
                match = await self._find_price(token, page)
                if not await self._is_current_purchase(draft_id, prompt):
                    return
                if match is None or quantity > self._purchase_limit(match[0]):
                    return await self.show(page, OFFER_CHANGED)
                offer, price = match
                result = await self.logic.buy(offer.code, price, quantity)
                is_current = await self._is_current_purchase(draft_id, prompt)
                if is_current:
                    await self._cancel_purchase()
                return await self.answer([AnswerBody(
                    text=self.text.purchased(result),
                    reply_markup=self.IKB.back_to_catalog(page),
                    edit_message=is_current,
                )])
        except LockError:
            return

    async def _is_current_purchase(self, draft_id: str, prompt: tuple[int, int]) -> bool:
        return (
            await self.fsm.get_state() == ShopState.confirm.state
            and await self.fsm.get_message() == prompt
            and await self.fsm.get_value('draft_id') == draft_id
        )
