from app.logic.base import BaseLogic
from app.logic.utils import class_decor


SHOP_PAGE_SIZE = 8


@class_decor
class ShopLogic(BaseLogic):
    async def offers_page(self, page: int):
        first = await self.client.shop_pages(page=0, per_page=SHOP_PAGE_SIZE)
        offers = list(first.offers)
        for source_page in range(1, first.pages):
            data = await self.client.shop_pages(page=source_page, per_page=SHOP_PAGE_SIZE)
            offers.extend(data.offers)
        offers = [offer for offer in offers if not offer.availability.blocked_by
                  and all(value > 0 for value in offer.availability.remaining.values())]
        count = len(offers)
        pages = max(1, (count + SHOP_PAGE_SIZE - 1) // SHOP_PAGE_SIZE)
        page = max(0, min(page, pages - 1))
        start = page * SHOP_PAGE_SIZE
        return self.schemas.ShopOfferPage(offers=offers[start:start + SHOP_PAGE_SIZE], count=count, page=page, pages=pages)

    async def offers(self):
        return await self.client.shop_list()

    async def buy(self, code: str, price: str, quantity: int = 1):
        return await self.client.shop_buy(self.schemas.ShopBuy(price=price, quantity=quantity), code=code)
