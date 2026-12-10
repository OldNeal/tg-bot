from random import choice
from typing import Literal

import chess

from app.exception.minigame import (
    ChessCheckmateError, ChessChoosePieceError, ChessFinishedError, ChessKingInCheckError, ChessMoveError,
    ChessSquareError,
)
from app.logic.base import BaseLogic
from app.logic.minigames.chess_game import ChessGame
from app.logic.utils import class_decor
from app.validate.minigame import ChessBoardState, MiniGameRound


@class_decor
class MiniGameLogic(BaseLogic):
    def chess_board(self, data: dict | None = None, selected: str | None = None) -> ChessBoardState:
        game = ChessGame.from_dict(data) if data is not None else ChessGame()
        outcome = game.outcome()
        captured_by_white, captured_by_black = game.captured_pieces()
        legal_moves = list(game.board.legal_moves)
        movable_squares = sorted({chess.square_name(move.from_square) for move in legal_moves})
        legal_squares = set()
        attacked_squares = set()
        if selected is not None:
            square = chess.parse_square(selected)
            attacked_squares.update(chess.square_name(target) for target in game.board.attacks(square))
            legal_squares.update(
                chess.square_name(move.to_square) for move in legal_moves if move.from_square == square
            )
        return ChessBoardState(
            game=game.to_dict(),
            squares=[[
                piece.symbol() if (piece := game.board.piece_at(chess.square(file, rank))) else None
                for file in range(8)
            ] for rank in range(7, -1, -1)],
            white_turn=game.turn,
            finished=outcome is not None,
            is_check=game.is_check(),
            is_checkmate=game.is_checkmate(),
            captured_by_white=captured_by_white,
            captured_by_black=captured_by_black,
            winner=outcome.winner if outcome else None,
            selected=selected,
            movable_squares=movable_squares,
            legal_squares=sorted(legal_squares),
            attacked_squares=sorted(attacked_squares - legal_squares),
        )

    def chess_select(self, data: dict, selected: str | None, square: str) -> ChessBoardState:
        if square not in chess.SQUARE_NAMES:
            raise ChessSquareError()
        game = ChessGame.from_dict(data)
        if game.is_checkmate():
            raise ChessCheckmateError()
        if game.outcome():
            raise ChessFinishedError()
        piece = game.board.piece_at(chess.parse_square(square))
        if selected:
            if selected == square:
                return self.chess_board(data)
            if not (piece and piece.color == game.turn) and square not in self.chess_board(data, selected).legal_squares:
                raise ChessMoveError()
        if piece and piece.color == game.turn:
            selected = square
        elif selected:
            uci = selected + square
            moves = game.legal_moves()
            if uci not in moves and uci + 'q' in moves:
                uci += 'q'
            if uci not in moves:
                if game.leaves_king_in_check(uci):
                    raise ChessKingInCheckError()
                raise ChessMoveError()
            game.move(uci)
            selected = None
        else:
            raise ChessChoosePieceError()
        return self.chess_board(game.to_dict(), selected)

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
