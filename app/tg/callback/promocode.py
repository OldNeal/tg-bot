from app.tg.callback.base import BaseCall


class PromoCodeCall(BaseCall, prefix='promo'):
    action: str
    page: int = 0
    item_id: int = 0
