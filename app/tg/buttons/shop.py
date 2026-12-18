from aiogram.types import InlineKeyboardButton

from app.core.schemas import ItemInfo, ShopOffer
from app.tg.buttons.base import BotIKB
from app.tg.callback.base import MenuCall
from app.tg.callback.shop import ShopBuyCall, ShopConfirmCall, ShopOfferCall, ShopPageCall
from app.validate.shop import has_free_price, offer_token, price_token


class ShopIKB(BotIKB):
    def catalog(self, offers: list[ShopOffer], page: int, pages: int):
        for offer in offers:
            item = offer.item
            marker = ('⛔ ' if offer.availability.blocked_by else '') + ('🎁 ' if has_free_price(offer) else '')
            self.builder.button(
                text=f'{marker}{item.emodzi or "📦"} {item.name}'[:60],
                callback_data=ShopOfferCall(tg_id=self.tg_id, token=offer_token(offer.code), page=page),
            )
        self.builder.adjust(1)
        navigation = []
        if page > 0:
            navigation.append(InlineKeyboardButton(text='⬅️', callback_data=ShopPageCall(tg_id=self.tg_id, page=page - 1).pack()))
        if page + 1 < pages:
            navigation.append(InlineKeyboardButton(text='➡️', callback_data=ShopPageCall(tg_id=self.tg_id, page=page + 1).pack()))
        if navigation:
            self.builder.row(*navigation)
        self.builder.row(InlineKeyboardButton(text='↩️ В меню', callback_data=MenuCall(where='main', tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def offer(self, offer: ShopOffer, page: int):
        if not offer.availability.blocked_by:
            for price, items in offer.prices.items():
                parts = [ItemInfo.model_validate(item) for item in items]
                label = ', '.join(f'{item.emodzi or "📦"} {item.name} × {item.quantity or 1}' for item in parts)
                button_text = f'Купить: {label}' if parts else '🎁 Получить бесплатно'
                self.builder.button(text=button_text[:60], callback_data=ShopBuyCall(
                    tg_id=self.tg_id, token=price_token(offer, price, items), page=page,
                ))
        self.builder.adjust(1)
        self.builder.row(InlineKeyboardButton(text='↩️ К товарам', callback_data=ShopPageCall(tg_id=self.tg_id, page=page).pack()))
        return self.builder.as_markup()

    def back_to_catalog(self, page: int):
        self.builder.button(text='🛒 Вернуться в магазин', callback_data=ShopPageCall(tg_id=self.tg_id, page=page))
        return self.builder.as_markup()

    def purchase(self, offer: ShopOffer, page: int, draft_id: str | None = None):
        if draft_id is not None:
            self.builder.button(
                text='✅ Подтвердить', callback_data=ShopConfirmCall(tg_id=self.tg_id, draft_id=draft_id),
            )
        self.builder.button(
            text='↩️ К товару', callback_data=ShopOfferCall(tg_id=self.tg_id, token=offer_token(offer.code), page=page),
        )
        return self.builder.adjust(1).as_markup()
