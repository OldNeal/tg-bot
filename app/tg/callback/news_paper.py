from typing import Literal

from app.tg.callback.base import AccertCancelCall, BaseCall, ContextPageCall

class NewsPaperCall(BaseCall, prefix='np', full_name='news_paper'):
    pass

class NewsPaperSearchCall(NewsPaperCall, prefix='nps', full_name='news_paper_search'):
    pass

class NewsPaperCreateCall(NewsPaperCall, prefix='npc', full_name='news_paper_create'):
    pass

class NewsPaperMenuCall(NewsPaperCall, prefix='npm', full_name='news_paper_menu'):
    pass

class NewsPaperPageCall(NewsPaperCall, prefix='npp', full_name='news_paper_page'):
    page: int
    mode: Literal[
        'search', 'all', 'list', 'editors', 'readers',
        'subscribe', 'unsubscribe', 'notify', 'make_editor', 'fire_editor',
    ] = 'search'
    news_paper_id: int | None = None

class NewsPaperActionCall(NewsPaperCall, prefix='npa', full_name='news_paper_action'):
    action: Literal['subscribe', 'unsubscribe', 'notify', 'make_editor', 'fire_editor']
    news_paper_id: int

class ReaderCall(NewsPaperCall, prefix='rea', full_name='reader'):
    purpose_tg_id: int
    news_paper_id: int

class NewsPaperSubscribeCall(NewsPaperCall, prefix='nps2', full_name='news_paper_subscribe'):
    news_paper_id: int

class NewsPaperUnsubscribeCall(NewsPaperCall, AccertCancelCall, prefix='npu', full_name='news_paper_unsubscribe'):
    news_paper_id: int

class NewsPaperNotifyCall(NewsPaperCall, prefix='npn', full_name='news_paper_notify'):
    news_paper_id: int

class NewsPaperCaptureCall(NewsPaperCall, prefix='npc2', full_name='news_paper_capture'):
    news_paper_id: int

class NewsPaperDeleteCall(NewsPaperCall, AccertCancelCall, prefix='npd', full_name='news_paper_delete'):
    news_paper_id: int

class NewsPaperMakeEditorCall(ReaderCall, prefix='npme', full_name='news_paper_make_editor'):
    pass

class NewsPaperFireEditorCall(ReaderCall, prefix='npfe', full_name='news_paper_fire_editor'):
    pass

class NewsPaperGiveCall(ReaderCall, AccertCancelCall, prefix='npg', full_name='news_paper_give'):
    pass

class NewsPaperInfoCall(NewsPaperCall, prefix='npi', full_name='news_paper_info'):
    news_paper_id: int

class NewsPaperInfoDescCall(NewsPaperInfoCall, prefix='npid', full_name='news_paper_info_desc'):
    pass

class NewsPaperSettingsCall(NewsPaperCall, prefix='nps3', full_name='news_paper_settings'):
    news_paper_id: int

class NewsPaperSettingsRedactCall(NewsPaperSettingsCall, prefix='npsr', full_name='news_paper_settings_redact'):
    pass

class NewsPaperSettingsModeCall(NewsPaperSettingsCall, prefix='npsm', full_name='news_paper_settings_mode'):
    is_json: bool = False

class NewsPaperSettingsGroupCall(NewsPaperSettingsCall, prefix='npsg', full_name='news_paper_settings_group'):
    tag: str

class NewsPaperSettingsGroupDefaultCall(NewsPaperSettingsGroupCall, prefix='pgd', full_name='paper_group_default'):
    pass

class NewsPaperSettingEditCall(NewsPaperSettingsCall, prefix='npse', full_name='news_paper_setting_edit'):
    tag: str

class NewsPaperSettingsDefaultCall(NewsPaperSettingsCall, prefix='npsd', full_name='news_paper_settings_default'):
    tag: str | None = None
    is_all: bool = False

class NewsPaperContextPageCall(ContextPageCall, prefix='npcp', full_name='news_paper_context_page'):
    pass
