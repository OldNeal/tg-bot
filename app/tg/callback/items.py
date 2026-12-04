from app.tg.callback.base import BaseCall, PageCall


class ItemInventoryCall(BaseCall, prefix='item_inventory'):
    pass


class ItemInfoCall(BaseCall, prefix='item_info'):
    item_id: int
    source: str
    page: int
    owned_quantity: int | None = None


class ItemQuantityCall(ItemInfoCall, prefix='item_quantity'):
    action: str


class ItemTransferCall(BaseCall, prefix='item_transfer'):
    item_id: int
    page: int


class ItemTransferSelectCall(ItemTransferCall, prefix='item_transfer_select'):
    pass


class ItemTransferPageCall(PageCall, prefix='item_transfer_page'):
    pass


class ItemTransferFieldCall(BaseCall, prefix='tr_field'):
    field: str


class ItemTransferUsersPageCall(PageCall, prefix='tr_users_page'):
    pass


class ItemTransferUserCall(BaseCall, prefix='tr_user'):
    user_id: int


class ItemActionCall(ItemInfoCall, prefix='item_action'):
    action: str



class ItemInventoryPageCall(PageCall, prefix='item_inventory_page'):
    pass


class ItemsPageCall(PageCall, prefix='items_page'):
    pass
