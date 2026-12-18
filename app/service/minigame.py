from html import escape
from typing import Literal

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import User

from app.core.schemas import ChessStoredBoard

from app.exception.minigame import ChessAwaitingOpponentError, ChessExpiredError, ChessOpponentError
from app.logic.minigame import MiniGameLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.minigame import MiniGameIKB
from app.tg.text.minigame import MiniGameText
from app.tg.fsm.utils import MiniGameFSM


class MiniGameService(BaseService):
    fsm_class = MiniGameFSM
    logic_class = MiniGameLogic
    logic: MiniGameLogic
    text_class = MiniGameText
    text: type[MiniGameText]
    ikb_class = MiniGameIKB
    IKB: MiniGameIKB

    async def start(self):
        return await self.answer([AnswerBody(text=self.text.invitation(), reply_markup=self.IKB.choices())])

    async def play(self, player_choice: Literal['rock', 'paper', 'scissors']):
        game = await self.logic.play(player_choice)
        return await self.answer([AnswerBody(
            text=self.text.round_result(game),
            data=game,
            reply_markup=self.IKB.choices(),
        )])

    async def start_chess(self):
        board = await self.logic.chess_start()
        messages = await self._show_chess(board)
        await self.fsm.update_data(game_id=board.game_id)
        await self.fsm.save_message(messages[0].chat.id, messages[0].message_id)

    async def _chess_game(self):
        game_id = await self.fsm.get_value('game_id')
        chat_id, message_id = await self.fsm.get_message()
        message = self.callback.message
        if not game_id or message_id != message.message_id or (chat_id is not None and chat_id != message.chat.id):
            raise ChessExpiredError()
        return game_id

    async def _show_chess(self, board: ChessStoredBoard, *, shared: bool = False, new: bool = False):
        keyboard = self.IKB.new
        if board.status in ('pending', 'choosing', 'cancelled', 'declined'):
            text = self.text.chess_lobby(board)
            markup = keyboard.lobby(board) if board.status in ('pending', 'choosing') else None
        else:
            text = self.text.chess_board(board)
            markup = keyboard.board(board, shared=shared)
        try:
            return await self.answer([AnswerBody(
                text=text, reply_markup=markup, auto_delete=False, edit_message=False if new else None,
            )])
        except TelegramBadRequest as error:
            if self.callback is None or 'message is not modified' not in error.message.lower():
                raise

    async def select_chess(self, square):
        game_id = await self._chess_game()
        await self._show_chess(await self.logic.chess_select(game_id, square))

    async def chess_action(self, action: Literal['choose', 'resign']):
        game_id = await self._chess_game()
        await self.shared_chess_action(game_id, action, shared=False)

    async def challenge_chess(self, opponent: User | None = None):
        if opponent and (opponent.is_bot or opponent.id == self.tg_id):
            raise ChessOpponentError()
        await self._show_chess(await self.logic.chess_challenge(opponent), shared=True, new=True)

    async def invite_in_group(self):
        await self.answer([AnswerBody(
            text='♟️ Чтобы вызвать соперника, отправьте /chess в группе или ответьте этой командой на его сообщение.',
            edit_message=False,
        )])

    async def join_chess(self, game_id: int, token: str):
        await self._show_chess(await self.logic.chess_join(game_id, token), shared=True)

    async def choose_chess_color(self, game_id: int, color: Literal['white', 'black', 'random']):
        board = await self.logic.chess_board(game_id)
        if board.status == 'pending' and not board.opponent:
            raise ChessAwaitingOpponentError()
        await self._show_chess(await self.logic.chess_color(game_id, color), shared=True)

    async def shared_chess_select(self, game_id: int, square: str):
        await self._show_chess(await self.logic.chess_select(game_id, square), shared=True)

    async def export_chess(self, game_id: int):
        await self.send_chess_pgn(game_id)

    async def shared_chess_action(self, game_id: int, action: str, *, shared: bool = True):
        if action == 'pgn':
            await self.send_chess_pgn(game_id)
            return
        if action in ('resign', 'view'):
            board = await self.logic.chess_board(game_id)
            if action == 'view':
                await self._show_chess(board, shared=shared)
            elif board.finished:
                await self._show_chess(board, shared=shared)
            else:
                await self.answer([AnswerBody(
                    text=f'🏳 Сдаться в партии №{game_id}?',
                    reply_markup=self.IKB.new.resign(game_id, self.message.message_id),
                    edit_message=False, auto_delete=False,
                )])
            return
        await self._show_chess(await self.logic.chess_action(game_id, action), shared=shared)

    async def confirm_chess_resign(self, game_id: int, board_id: int, confirmed: bool):
        if confirmed:
            board = await self.logic.chess_board(game_id)
            if not board.finished:
                board = await self.logic.chess_action(game_id, 'resign')
            try:
                await self.bot.edit_message_text(
                    chat_id=self.chat.id, message_id=board_id, text=self.text.chess_board(board),
                    reply_markup=self.IKB.new.board(board, shared=board.opponent is not None),
                )
            except TelegramBadRequest as error:
                if 'message is not modified' not in error.message.lower():
                    await self._show_chess(board, shared=board.opponent is not None, new=True)
        await self.delete_callback_message()

    async def send_chess_pgn(self, game_id: int):
        pgn = (await self.logic.chess_pgn(game_id)).pgn
        if not pgn:
            raise ChessExpiredError()
        parts, part, length = [], [], 0
        for character in pgn:
            size = len(character.encode('utf-16-le')) // 2
            if length + size > 3500:
                parts.append(''.join(part))
                part, length = [], 0
            part.append(character)
            length += size
        if part:
            parts.append(''.join(part))
        await self.answer([
            AnswerBody(
                text=f'📋 PGN партии №{game_id}'
                     f'{f" · {index}/{len(parts)}" if len(parts) > 1 else ""}\n<pre>{escape(part)}</pre>',
                edit_message=False, auto_delete=False,
            )
            for index, part in enumerate(parts, 1)
        ])
