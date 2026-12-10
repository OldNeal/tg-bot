from aiogram.types import InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from app.tg.callback.minigame import MiniGamePlayCall, ChessSquareCall, ChessInactiveCall, ChessActionCall
from app.tg.text.minigame import ChessEmodzi
from app.validate.minigame import ChessBoardState


class MiniGameIKB(BotIKB):
    def choices(self):
        for choice, label in [('rock', '🪨 Камень'), ('paper', '📄 Бумага'), ('scissors', '✂️ Ножницы')]:
            self.builder.button(
                text=label,
                callback_data=MiniGamePlayCall(tg_id=self.tg_id, choice=choice),
            )
        return self.builder.adjust(3).as_markup()

    def board(self, board: ChessBoardState, *, finished: bool = False, winner: bool | None = None) -> InlineKeyboardMarkup:
        finished = finished or board.finished
        if board.finished:
            winner = board.winner
        for row, pieces in enumerate(board.squares):
            rank = 7 - row
            for file, piece in enumerate(pieces):
                square = f'{chr(97 + file)}{rank + 1}'
                own_piece = bool(piece and piece.isupper() == board.white_turn)
                if finished:
                    active = False
                    style = ('success' if piece.isupper() == winner else 'danger') if piece in ('K', 'k') and winner is not None else None
                elif board.selected:
                    style = ('primary' if square == board.selected else
                             'success' if square in board.legal_squares else
                             None if own_piece else
                             'danger' if square in board.attacked_squares else None)
                    active = (square == board.selected or square in board.legal_squares
                              or square in board.attacked_squares or own_piece)
                else:
                    active = own_piece
                    style = 'primary' if active else None
                self.builder.button(
                    text=' ',
                    icon_custom_emoji_id=ChessEmodzi.TRANSPARENT[piece] if piece else None,
                    style=style,
                    callback_data=(ChessSquareCall(tg_id=self.tg_id, square=square)
                                   if active else ChessInactiveCall(tg_id=self.tg_id)),
                )
        if finished:
            return self.builder.adjust(8).as_markup()
        if board.selected:
            self.builder.button(text='Выбрать другую фигуру', callback_data=ChessActionCall(tg_id=self.tg_id, action='choose'))
        self.builder.button(text='🏳 Сдаться', callback_data=ChessActionCall(tg_id=self.tg_id, action='resign'))
        return self.builder.adjust(8, 8, 8, 8, 8, 8, 8, 8, 2).as_markup()
