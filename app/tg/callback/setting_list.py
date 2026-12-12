from app.tg.callback.base import BaseCall


class ListCall(BaseCall, prefix="sl", full_name="setting_list"):
    tag: str
    action: str
    index: int = 0
    revision: str = ""
    entity_id: int = 0


class UserListCall(ListCall, prefix="slu", full_name="user_setting_list"):
    pass


class ChatListCall(ListCall, prefix="slc", full_name="chat_setting_list"):
    pass


class OrganListCall(ListCall, prefix="slo", full_name="organ_setting_list"):
    pass


class PaperListCall(ListCall, prefix="slp", full_name="paper_setting_list"):
    pass
