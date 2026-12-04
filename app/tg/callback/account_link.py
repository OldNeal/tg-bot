from enum import StrEnum

from app.tg.callback.base import BaseCall


class MainDiscordLinkCall(BaseCall, prefix='main_discord_link'):
    pass


class DiscordUnlinkCall(BaseCall, prefix='ds_unlink'):
    discord_id: int
    confirmed: bool = False


class LinkAction(StrEnum):
    SHOW = 'show'
    CODE = 'code'
    ACCEPT = 'accept'
    FINISH = 'finish'
    CLOSE = 'close'


class LinkActionCall(BaseCall, prefix='al'):
    action: LinkAction
    request: str
