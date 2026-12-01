from app.tg.callback.base import BaseCall

class ChatInfoCall(BaseCall, prefix='chat_info'):
    pass

class ChatSettingsCall(BaseCall, prefix='chat_settings'):
    pass

class ChatSettingsRedactCall(BaseCall, prefix='chat_settings_redact'):
    pass

class ChatSettingsDefaultCall(BaseCall, prefix='chat_settings_default'):
    tag: str | None = None
    is_all: bool = False

class ChatSettingsModeCall(BaseCall, prefix='chat_settings_mode'):
    is_json: bool = False

class ChatSettingsGroupCall(BaseCall, prefix='chat_settings_group'):
    tag: str

class ChatSettingsGroupDefaultCall(ChatSettingsGroupCall, prefix='chat_group_default'):
    pass

class ChatSettingEditCall(BaseCall, prefix='chat_setting_edit'):
    tag: str


class ChatDeleteCall(BaseCall, prefix="chat_delete"):
    chat_id: int
    confirmed: bool | None = None
