from app.tg.callback.base import BaseCall, PageCall


class ItemInventoryCall(BaseCall, prefix='ii', full_name='item_inventory'):
    pass


class ItemInfoCall(BaseCall, prefix='ii2', full_name='item_info'):
    item_id: int
    source: str
    page: int
    owned_quantity: int | None = None


class ItemQuantityCall(ItemInfoCall, prefix='iq', full_name='item_quantity'):
    action: str


class ItemTransferCall(BaseCall, prefix='it', full_name='item_transfer'):
    item_id: int
    page: int


class ItemTransferSelectCall(ItemTransferCall, prefix='its', full_name='item_transfer_select'):
    pass


class ItemTransferPageCall(PageCall, prefix='itp', full_name='item_transfer_page'):
    pass


class ItemTransferFieldCall(BaseCall, prefix='itf', full_name='item_transfer_field', legacy_prefix='tr_field'):
    field: str


class ItemTransferUsersPageCall(PageCall, prefix='itup', full_name='item_transfer_users_page', legacy_prefix='tr_users_page'):
    pass


class ItemTransferUserCall(BaseCall, prefix='itu', full_name='item_transfer_user', legacy_prefix='tr_user'):
    user_id: int


class ItemActionCall(ItemInfoCall, prefix='ia', full_name='item_action'):
    action: str


class ItemUseCall(BaseCall, prefix='iu', full_name='item_use'):
    item_id: int
    page: int
    action_token: str


class ItemUseSelectedActionCall(ItemUseCall, prefix='iusa', full_name='item_use_selected_action'):
    pass


class ItemInstancePageCall(ItemUseCall, prefix='iipg'):
    instance_page: int


class ItemUseSelectCall(BaseCall, prefix='iusel', full_name='item_use_select'):
    item_id: int
    page: int


class ItemUsePageCall(PageCall, prefix='iup', full_name='item_use_page'):
    pass


class ItemUseStepCall(BaseCall, prefix='ius', full_name='item_use_step'):
    draft_id: str
    step: int


class ItemUseChoiceCall(ItemUseStepCall, prefix='iuc', full_name='item_use_choice'):
    option: int

class ItemInventoryPageCall(PageCall, prefix='iip', full_name='item_inventory_page'):
    pass


class ItemsPageCall(PageCall, prefix='ip', full_name='items_page'):
    pass

class ItemDraftBackCall(BaseCall, prefix='idb', full_name='item_draft_back'):
    pass


class UnifiedUseCall(BaseCall, prefix='uuc', full_name='unified_use'):
    choice: int
