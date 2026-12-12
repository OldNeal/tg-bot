from html import escape

from app.core.schemas import ItemInfo, ShopOffer, ShopPurchase
from app.tg.text.base import BaseText
from app.validate.shop import has_free_price


class ShopText(BaseText):
    @staticmethod
    def item(item: ItemInfo | dict) -> str:
        item = ItemInfo.model_validate(item)
        return f'{escape(item.emodzi or "📦")} {escape(item.name)} × {item.quantity or 1}'

    @staticmethod
    def catalog(count: int, page: int, pages: int) -> str:
        if not count:
            return '🛒 Магазин пока пуст.'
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
