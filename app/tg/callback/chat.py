from app.tg.callback.base import BaseCall

class ChatInfoCall(BaseCall, prefix='ci', full_name='chat_info'):
    pass

class ChatSettingsCall(BaseCall, prefix='cs', full_name='chat_settings'):
    pass

class ChatSettingsRedactCall(BaseCall, prefix='csr', full_name='chat_settings_redact'):
    pass

class ChatSettingsDefaultCall(BaseCall, prefix='csd', full_name='chat_settings_default'):
    tag: str | None = None
    is_all: bool = False

class ChatSettingsModeCall(BaseCall, prefix='csm', full_name='chat_settings_mode'):
    is_json: bool = False

class ChatSettingsGroupCall(BaseCall, prefix='csg', full_name='chat_settings_group'):
    tag: str

class ChatSettingsGroupDefaultCall(ChatSettingsGroupCall, prefix='cgd', full_name='chat_group_default'):
    pass

class ChatSettingEditCall(BaseCall, prefix='cse', full_name='chat_setting_edit'):
    tag: str


class ChatDeleteCall(BaseCall, prefix='cd', full_name='chat_delete'):
    chat_id: int
    confirmed: bool | None = None
