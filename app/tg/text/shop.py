from html import escape

from app.core.schemas import ItemInfo, ShopOffer, ShopPurchase
from app.tg.text.base import BaseText
from app.validate.shop import has_free_price


class ShopText(BaseText):
    @staticmethod
    def item(item: ItemInfo | dict, multiplier: int = 1) -> str:
        item = ItemInfo.model_validate(item)
        return f'{escape(item.emodzi or "📦")} {escape(item.name)} × {(item.quantity or 1) * multiplier}'

    @staticmethod
    def catalog(count: int, page: int, pages: int) -> str:
        if not count:
            return '🛒 Магазин пока пуст'
        return f'🛒 <b>Магазин</b>\nВыберите товар. Страница {page + 1} из {pages}.'

    @classmethod
    def offer(cls, offer: ShopOffer) -> str:
        item = offer.item
        text = f'🛒 <b>{escape(item.name)}</b>'
        if item.description:
            text += f'\n\n{escape(item.description)}'
        if has_free_price(offer):
            text += '\n\n🎁 Можно получить бесплатно.'
        if offer.availability.blocked_by:
            text += '\n\n⛔ Сейчас товар недоступен.'
        if 'organ_member' in offer.availability.blocked_by:
            text += '\nДля покупки вступите в организацию.'
        labels = {'stock': 'Остаток', 'per_user': 'На пользователя', 'day': 'За день',
                  'week': 'За неделю', 'month': 'За месяц', 'custom': 'За период'}
        if offer.availability.remaining:
            text += '\n\n' + '\n'.join(
                f'{labels.get(key, escape(key))}: {escape(str(value))}'
                for key, value in offer.availability.remaining.items()
            )
        return text

    @classmethod
    def purchased(cls, result: ShopPurchase) -> str:
        if not result.paid:
            return f'🎁 Получено бесплатно: {cls.item(result.item)}'
        return f'✅ Куплено: {cls.item(result.item)}\nОплачено: {", ".join(cls.item(item) for item in result.paid)}'

    @classmethod
    def purchase_quantity(cls, offer: ShopOffer, price: str, maximum: int, *, is_reply: bool) -> str:
        items = offer.prices[price]
        cost = ', '.join(cls.item(item) for item in items) if items else 'бесплатно'
        text = f'🛒 <b>{escape(offer.item.name)}</b>\n\nЦена за 1 шт.: {cost}\n\nВведите количество от 1 до {maximum}'
        return text

    @classmethod
    def purchase_confirmation(cls, offer: ShopOffer, price: str, quantity: int) -> str:
        items = offer.prices[price]
        cost = ', '.join(cls.item(item, quantity) for item in items) if items else 'бесплатно'
        return f'🛒 <b>Подтверждение покупки</b>\n\n{cls.item(offer.item, quantity)}\nК оплате: {cost}\n\nПодтвердите покупку'
