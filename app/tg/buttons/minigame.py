from aiogram.types import InlineKeyboardMarkup

from app.core.schemas import ChessStoredBoard
from app.tg.buttons.base import BotIKB
from app.tg.callback.minigame import (
    ChessActionCall, ChessColorCall, ChessInactiveCall, ChessJoinCall, ChessOpenDeclineCall, ChessResignCall,
    ChessSharedActionCall, ChessSharedSquareCall, ChessSquareCall, MiniGamePlayCall,
)
from app.tg.text.minigame import ChessEmodzi


class MiniGameIKB(BotIKB):
    def choices(self):
        for choice, label in [('rock', '🪨 Камень'), ('paper', '📄 Бумага'), ('scissors', '✂️ Ножницы')]:
            self.builder.button(
                text=label,
                callback_data=MiniGamePlayCall(tg_id=self.tg_id, choice=choice),
            )
        return self.builder.adjust(3).as_markup()

    def board(self, board: ChessStoredBoard, *, shared: bool = False) -> InlineKeyboardMarkup:
        rows = range(8) if board.white_turn else range(7, -1, -1)
        files = range(8) if board.white_turn else range(7, -1, -1)
        for row in rows:
            rank = 8 - row
            for file in files:
                piece = board.squares[row][file]
                square = f'{chr(97 + file)}{rank}'
                own_piece = bool(piece and piece.isupper() == board.white_turn)
                if board.finished:
                    active = False
                    style = None
                    if piece in ('K', 'k') and board.winner is not None:
                        style = 'success' if piece.isupper() == board.winner else 'danger'
                elif board.selected:
                    active = own_piece or square in board.legal_squares or square in board.attacked_squares
                    style = None
                    if square == board.selected:
                        style = 'primary'
                    elif square in board.legal_squares:
                        style = 'success'
                    elif not own_piece and square in board.attacked_squares:
                        style = 'danger'
                else:
                    active = own_piece
                    style = 'primary' if active else None

                if not active:
                    callback = ChessInactiveCall(tg_id=self.tg_id, is_check=not shared)
                elif shared:
                    callback = ChessSharedSquareCall(tg_id=0, is_check=False, game_id=board.game_id, square=square)
                else:
                    callback = ChessSquareCall(tg_id=self.tg_id, square=square)
                self.builder.button(
                    text=' ',
                    icon_custom_emoji_id=ChessEmodzi.TRANSPARENT[piece] if piece else None,
                    style=style, callback_data=callback,
                )

        if board.finished:
            self.builder.button(text='📋 Получить PGN', callback_data=self._shared_action(board.game_id, 'pgn'))
            return self.builder.adjust(8, 8, 8, 8, 8, 8, 8, 8, 1).as_markup()

        actions = [('resign', '🏳 Сдаться')]
        if board.selected:
            actions.insert(0, ('choose', '↩️ Снять выбор'))
        for action, label in actions:
            callback = (self._shared_action(board.game_id, action) if shared
                        else ChessActionCall(tg_id=self.tg_id, action=action))
            self.builder.button(text=label, callback_data=callback)
        return self.builder.adjust(8, 8, 8, 8, 8, 8, 8, 8, 2).as_markup()

    @staticmethod
    def _shared_action(game_id, action, tg_id: int = 0):
        return ChessSharedActionCall(tg_id=tg_id, is_check=bool(tg_id), game_id=game_id, action=action)

    def lobby(self, board: ChessStoredBoard) -> InlineKeyboardMarkup:
        game_id = board.game_id
        if board.status == 'pending':
            if board.opponent:
                for action, text in (('accept', '✅ Принять'), ('decline', '❌ Отклонить')):
                    self.builder.button(text=text, callback_data=self._shared_action(
                        game_id, action, board.opponent.tg_id or 0,
                    ))
            elif board.invite_token:
                self.builder.button(text='✅ Принять вызов', callback_data=ChessJoinCall(
                    tg_id=0, is_check=False, game_id=game_id, token=board.invite_token,
                ))
                self.builder.button(text='❌ Отклонить', callback_data=ChessOpenDeclineCall(
                    tg_id=0, is_check=False,
                ))
        if board.status in ('pending', 'choosing'):
            if board.status == 'choosing' or board.opponent:
                for color, label in (('white', '⚪️ Белые'), ('black', '⚫️ Чёрные'), ('random', '🎲 Жребий')):
                    self.builder.button(text=label, callback_data=ChessColorCall(
                        tg_id=0, is_check=False, game_id=game_id, color=color,
                    ))
            self.builder.button(text='❌ Отменить вызов', callback_data=self._shared_action(
                game_id, 'cancel', board.owner.tg_id if board.owner and board.owner.tg_id else 0,
            ))
        accept_buttons = 2 if board.opponent or board.invite_token else 0
        rows = ([accept_buttons] if board.status == 'pending' and accept_buttons else [])
        if board.status == 'choosing' or board.opponent:
            rows.append(3)
        rows.append(1)
        return self.builder.adjust(*rows).as_markup()

    def resign(self, game_id: int, board_id: int) -> InlineKeyboardMarkup:
        for label, confirmed in (('🏳 Сдаться', True), ('↩️ Продолжить', False)):
            self.builder.button(text=label, callback_data=ChessResignCall(
                tg_id=self.tg_id, game_id=game_id, board_id=board_id, confirmed=confirmed,
            ))
        return self.builder.adjust(2).as_markup()
