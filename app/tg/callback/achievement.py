from typing import Literal

from app.tg.callback.base import BackCall, PageCall
from app.validate.achievement import AchievementOrigin


class AchievementPageCall(PageCall, prefix='ach', full_name='achievement_page'):
    page: int = 0
    show_all: bool = False
    origin: AchievementOrigin = AchievementOrigin.COMMAND


class AchievementCardCall(AchievementPageCall, prefix='achc', full_name='achievement_card'):
    code: str


class AchievementCardTokenCall(AchievementPageCall, prefix='acht', full_name='achievement_card_token'):
    code: str


class AchievementBackCall(BackCall, prefix='achb', full_name='achievement_back'):
    where: Literal['all', 'earned']
    page: int = 0
    origin: AchievementOrigin = AchievementOrigin.COMMAND
