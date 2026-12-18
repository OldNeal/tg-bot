from app.logic.base import BaseLogic
from app.logic.utils import class_decor


SHOP_PAGE_SIZE = 8


@class_decor
class ShopLogic(BaseLogic):
    async def offers_page(self, page: int):
        return await self.client.shop_pages(page=page, per_page=SHOP_PAGE_SIZE)

    async def offers(self):
        return await self.client.shop_list()

    async def buy(self, code: str, price: str, quantity: int = 1):
        return await self.client.shop_buy(self.schemas.ShopBuy(price=price, quantity=quantity), code=code)
