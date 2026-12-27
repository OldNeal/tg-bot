from app.tg.callback.base import BackCall, BaseCall, AccertCancelCall, PageCall, ContextPageCall

class MainCall(BaseCall, prefix='main', full_name='main'):
    pass

class MainInfoCall(MainCall, prefix='mi', full_name='main_info'):
    purpose_tg_id: int

class MainBackCall(BackCall, prefix='mb', full_name='main_back'):
    pass

class MyStateCall(MainCall, prefix='ms', full_name='my_state'):
    pass

class MainUsersCall(MainCall, prefix='mu', full_name='main_users'):
    pass

class MainUsersSearchCall(MainUsersCall, prefix='mus', full_name='main_users_search'):
    pass

class MainUsersSearchFieldCall(MainUsersCall, prefix='musf', full_name='main_users_search_field'):
    field: str

class MainUsersPageCall(PageCall, prefix='mup', full_name='main_users_page'):
    pass

class MainUserInfoCall(MainCall, prefix='mui', full_name='main_user_info'):
    user_id: int

class MainUserDiscordCall(MainCall, prefix='ud', full_name='user_discord'):
    user_id: int

class MainUserDeleteCall(MainCall, prefix='mud', full_name='main_user_delete'):
    user_id: int
    confirmed: bool | None = None

class MainUserSettingsCall(MainCall, prefix='mus2', full_name='main_user_settings'):
    pass

class MainUserSettingsRedactCall(MainCall, prefix='musr', full_name='main_user_settings_redact'):
    pass

class MainUserSettingsDefaultCall(MainCall, prefix='musd', full_name='main_user_settings_default'):
    tag: str | None = None
    is_all: bool = False

class MainUserSettingsModeCall(MainCall, prefix='musm', full_name='main_user_settings_mode'):
    is_json: bool = False

class MainUserSettingsGroupCall(MainCall, prefix='musg', full_name='main_user_settings_group'):
    tag: str

class MainUserSettingsGroupDefaultCall(MainUserSettingsGroupCall, prefix='ugd', full_name='user_group_default'):
    pass

class MainUserSettingEditCall(MainCall, prefix='mse', full_name='main_user_setting_edit'):
    tag: str


class MainInfoTextCall(MainCall, prefix='mit', full_name='main_info_text'):
    user_id: int

class MainInfoPhotoCall(MainCall, prefix='mip', full_name='main_info_photo'):
    user_id: int

class MainInfoByIdCall(MainCall, prefix='mii', full_name='main_info_id'):
    user_id: int

class MainInfoFromMemberCall(MainCall, prefix='mifm', full_name='main_info_from_member'):
    user_id: int

class MainInfoFromListMemberCall(MainCall, prefix='miflm', full_name='main_info_from_list_member'):
    user_id: int
    page: int
    context_ref: str

class MainUsersContextPageCall(ContextPageCall, prefix='mucp', full_name='main_users_context_page'):
    pass
