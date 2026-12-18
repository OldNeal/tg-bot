from app.exception.items import ItemQuantityRangeError


MAX_ITEM_VALUE = 2_147_483_647


def parse_item_quantity(text: str, maximum: int) -> int:
    try:
        quantity = int(text)
    except ValueError:
        raise ItemQuantityRangeError(maximum=maximum) from None
    if not 1 <= quantity <= maximum:
        raise ItemQuantityRangeError(maximum=maximum)
    return quantity
