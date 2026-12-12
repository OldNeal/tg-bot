from app.logic.base import BaseLogic
from app.logic.utils import class_decor


@class_decor
class ShopLogic(BaseLogic):
    async def offers_page(self, page: int):
        result = await self.client.shop_pages(page=page, per_page=8)
        if isinstance(result, self.schemas.HTTPValidationError):
            raise CoreError('Core отклонил запрос на просмотр магазина')
        return result

    async def offers(self):
        return await self.client.shop_list()

    async def buy(self, code: str, price: str):
        return await self.client.shop_buy(self.schemas.ShopBuy(price=price, quantity=1), code=code)
