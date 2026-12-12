from app.logic.shop import ShopLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.shop import ShopIKB
from app.tg.text.shop import ShopText
from app.validate.shop import offer_token, price_token


SHOP_PAGE_SIZE = 8


class ShopService(BaseService):
    logic_class: type[ShopLogic] = ShopLogic
    logic: ShopLogic
    text_class: type[ShopText] = ShopText
    text: type[ShopText]
    ikb_class: type[ShopIKB] = ShopIKB
    IKB: ShopIKB

    async def show(self, page: int = 0, notice: str | None = None):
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
        offers = (await self.logic.offers_page(page)).offers
        matches = [offer for offer in offers if offer_token(offer.code) == token]
        if len(matches) != 1:
            return await self.show(page, '⚠️ Предложение изменилось или больше недоступно.')
        offer = matches[0]
        return await self.answer([AnswerBody(
            text=self.text.offer(offer),
            reply_markup=self.IKB.offer(offer, page),
        )])

    async def buy(self, token: str, page: int):
        offers = (await self.logic.offers_page(page)).offers
        matches = [(offer, price) for offer in offers for price, items in offer.prices.items()
                   if price_token(offer, price, items) == token]
        if len(matches) != 1:
            return await self.show(page, '⚠️ Предложение изменилось. Проверьте цену ещё раз.')
        offer, price = matches[0]
        result = await self.logic.buy(offer.code, price)
        return await self.answer([AnswerBody(
            text=self.text.purchased(result),
            reply_markup=self.IKB.back_to_catalog(page),
        )])
