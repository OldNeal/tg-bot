import hashlib
import json

from app.core.schemas import ItemInfo, ShopOffer


def offer_token(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()[:16]


def has_free_price(offer: ShopOffer) -> bool:
    return any(not items for items in offer.prices.values())


def price_token(offer: ShopOffer, price: str, items: list) -> str:
    payload = [offer.code, offer.item.model_dump(mode='json'), price,
               [ItemInfo.model_validate(item).model_dump(mode='json') for item in items]]
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
