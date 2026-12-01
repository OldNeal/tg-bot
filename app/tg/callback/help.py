from app.tg.callback.base import BaseCall

class HelpCall(BaseCall, prefix='help'):
    pass

class CmdListCall(BaseCall, prefix='cmd_list'):
    pass

class BeyonderSistemCall(BaseCall, prefix='beyonder_sistem'):
    pass


class SettingsHelpCall(BaseCall, prefix='help_settings'):
    setting_type: str | None = None
    group: str | None = None
