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


class ChessSharedSquareCall(BaseCall, prefix='chsq', full_name='chess_shared_square'):
    game_id: int
    square: str


class ChessSharedActionCall(BaseCall, prefix='chsa', full_name='chess_shared_action'):
    game_id: int
    action: Literal['accept', 'decline', 'cancel', 'choose', 'resign', 'view', 'pgn']


class ChessInviteCall(BaseCall, prefix='chinv'):
    pass


class ChessJoinCall(BaseCall, prefix='chjoin'):
    game_id: int
    token: str


class ChessOpenDeclineCall(BaseCall, prefix='chdecl'):
    pass


class ChessColorCall(BaseCall, prefix='chcol'):
    game_id: int
    color: Literal['white', 'black', 'random']


class ChessResignCall(BaseCall, prefix='chres'):
    game_id: int
    board_id: int
    confirmed: bool
