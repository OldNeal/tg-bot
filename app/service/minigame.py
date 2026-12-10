from typing import Literal

from app.exception.minigame import ChessExpiredError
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
        board = self.logic.chess_board()
        messages = await self.answer([AnswerBody(text=self.text.chess_board(board), reply_markup=self.IKB.board(board))])
        await self.fsm.update_data(game=board.game, selected=None)
        await self.fsm.save_message(messages[0].chat.id, messages[0].message_id)

    async def _chess_game(self):
        data = await self.fsm.get_value('game')
        chat_id, message_id = await self.fsm.get_message()
        message = self.callback.message
        if not data or message_id != message.message_id or (chat_id is not None and chat_id != message.chat.id):
            raise ChessExpiredError()
        return data

    async def select_chess(self, square):
        data = await self._chess_game()
        selected = await self.fsm.get_value('selected')
        board = self.logic.chess_select(data, selected, square)
        keyboard = self.IKB.board(board)
        await self.answer([AnswerBody(text=self.text.chess_board(board), reply_markup=keyboard)])
        await self.fsm.update_data(game=board.game, selected=board.selected)

    async def chess_action(self, action: Literal['choose', 'resign']):
        data = await self._chess_game()
        board = self.logic.chess_board(data)
        if board.finished:
            raise ChessExpiredError()
        if action == 'choose':
            await self.answer([AnswerBody(text=self.text.chess_board(board), reply_markup=self.IKB.board(board))])
            await self.fsm.update_data(selected=None)
        else:
            await self.answer([AnswerBody(
                text=self.text.chess_resigned(board.white_turn),
                reply_markup=self.IKB.board(board, finished=True, winner=not board.white_turn),
            )])
            await self.fsm.clear_this_state()
