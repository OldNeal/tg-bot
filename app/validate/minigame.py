from typing import Literal

from app.validate.base import BaseValidate
from app.core.schemas import ChessBoardState


class MiniGameRound(BaseValidate):
    player_choice: Literal['rock', 'paper', 'scissors']
    bot_choice: Literal['rock', 'paper', 'scissors']
    result: Literal['win', 'draw', 'lose']
