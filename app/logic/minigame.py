from random import choice
from typing import Literal

from aiogram.types import User

from app.logic.base import BaseLogic, resolve_user_id
from app.logic.utils import class_decor
from app.validate.minigame import MiniGameRound


@class_decor
class MiniGameLogic(BaseLogic):
    async def chess_start(self):
        return await self.client.chess_game_start()

    async def chess_challenge(self, opponent: User | None = None):
        opponent_id = None
        if opponent is not None:
            opponent_id = await resolve_user_id(opponent.id, user=opponent, headers=self.headers)
        return await self.client.chess_challenge_create(
            self.schemas.ChessChallengeQuery(opponent_user_id=opponent_id),
        )

    async def chess_board(self, game_id: int):
        return await self.client.chess_game_board(game_id=game_id)

    async def chess_pgn(self, game_id: int):
        return await self.client.chess_game_pgn(game_id=game_id)

    async def chess_join(self, game_id: int, token: str):
        return await self.client.chess_game_join(game_id=game_id, data=self.schemas.ChessJoinQuery(token=token))

    async def chess_color(self, game_id: int, color):
        return await self.client.chess_game_color(game_id=game_id, data=self.schemas.ChessColorQuery(color=color))

    async def chess_select(self, game_id, square):
        return await self.client.chess_game_select(game_id=game_id, data=self.schemas.ChessSquareQuery(square=square))

    async def chess_action(self, game_id, action):
        return await self.client.chess_game_action(game_id=game_id, action=action)

    async def play(self, player_choice: Literal['rock', 'paper', 'scissors']) -> MiniGameRound:
        bot_choice = choice(('rock', 'paper', 'scissors'))
        if player_choice == bot_choice:
            result = 'draw'
        elif (player_choice, bot_choice) in {
            ('rock', 'scissors'), ('paper', 'rock'), ('scissors', 'paper'),
        }:
            result = 'win'
        else:
            result = 'lose'
        return MiniGameRound(player_choice=player_choice, bot_choice=bot_choice, result=result)
