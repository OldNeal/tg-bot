from app.tg.callback.base import BaseCall

class HelpCall(BaseCall, prefix='help', full_name='help'):
    pass

class CmdListCall(BaseCall, prefix='cl', full_name='cmd_list'):
    pass

class BeyonderSistemCall(BaseCall, prefix='bs', full_name='beyonder_sistem'):
    pass


class SettingsHelpCall(BaseCall, prefix='hs', full_name='help_settings'):
    setting_type: str | None = None
    group: str | None = None


class HelpLLMCall(BaseCall, prefix='hai', full_name='help_ai'):
    pass


class HelpLLMCancelCall(BaseCall, prefix='haic', full_name='help_ai_cancel'):
    pass


class MadnessHelpCall(BaseCall, prefix='hmad', full_name='help_madness'):
    pass
