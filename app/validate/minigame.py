from typing import Literal

from app.validate.base import BaseValidate


class MiniGameRound(BaseValidate):
    player_choice: Literal['rock', 'paper', 'scissors']
    bot_choice: Literal['rock', 'paper', 'scissors']
    result: Literal['win', 'draw', 'lose']


class ChessBoardState(BaseValidate):
    game: dict[str, str | list[str]]
    squares: list[list[str | None]]
    white_turn: bool
    finished: bool
    is_check: bool = False
    is_checkmate: bool = False
    captured_by_white: list[str] = []
    captured_by_black: list[str] = []
    winner: bool | None = None
    selected: str | None = None
    movable_squares: list[str] = []
    legal_squares: list[str] = []
    attacked_squares: list[str] = []
