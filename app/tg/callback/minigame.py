from typing import Literal

from app.tg.callback.base import BaseCall


class MiniGamePlayCall(BaseCall, prefix='mg_play', full_name='minigame_play'):
    choice: Literal['rock', 'paper', 'scissors']


class ChessSquareCall(BaseCall, prefix='ch_sq', full_name='minigame_chess_square'):
    square: str


class ChessInactiveCall(BaseCall, prefix='ch_no', full_name='minigame_chess_inactive'):
    pass


class ChessActionCall(BaseCall, prefix='ch_act', full_name='minigame_chess_action'):
    action: Literal['choose', 'resign']
