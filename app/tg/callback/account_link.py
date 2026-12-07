from enum import StrEnum

from app.tg.callback.base import BaseCall


class MainDiscordLinkCall(BaseCall, prefix='mdl', full_name='main_discord_link'):
    pass


class DiscordUnlinkCall(BaseCall, prefix='du', full_name='discord_unlink', legacy_prefix='ds_unlink'):
    discord_id: int
    confirmed: bool = False


class LinkAction(StrEnum):
    SHOW = 'show'
    CODE = 'code'
    ACCEPT = 'accept'
    FINISH = 'finish'
    CLOSE = 'close'


class LinkActionCall(BaseCall, prefix='al', full_name='link_action'):
    action: LinkAction
    request: str
