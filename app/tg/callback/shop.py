from app.tg.callback.base import BaseCall


class ShopPageCall(BaseCall, prefix='shp', full_name='shop_page'):
    page: int


class ShopOfferCall(BaseCall, prefix='shof', full_name='shop_offer'):
    token: str
    page: int


class ShopBuyCall(BaseCall, prefix='shb', full_name='shop_buy'):
    token: str
    page: int


class ShopConfirmCall(BaseCall, prefix='shc', full_name='shop_confirm'):
    draft_id: str

class ShopDraftBackCall(BaseCall, prefix='shdb', full_name='shop_draft_back'):
    pass
