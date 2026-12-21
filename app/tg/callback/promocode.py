from app.tg.callback.base import BaseCall


class PromoCodeCall(BaseCall, prefix='promo', full_name='promo'):
    action: str
    page: int = 0
    item_id: int = 0

class PromoRewardCall(BaseCall, prefix='prw', full_name='promo_reward'):
    reward_ref: str
    action: str
    item_id: int = 0
