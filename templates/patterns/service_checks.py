from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, call

from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import DeleteMessage

from templates.profile_card.buttons import ProfileCardIKB
from templates.profile_card.errors import ProfileCaptionError
from templates.profile_card.fsm import ProfileCardState
from templates.profile_card.models import ProfileCardData
from templates.profile_card.service import ProfileCardService
from templates.profile_card.text import ProfileCardText


class ProfileCardServiceChecks(IsolatedAsyncioTestCase):
    def setUp(self):
        self.service = object.__new__(ProfileCardService)
        self.service.logic = SimpleNamespace(
            own_card=AsyncMock(return_value=ProfileCardData(user_id=1, name='A < B')),
            account_settings=AsyncMock(
                return_value=SimpleNamespace(user=SimpleNamespace(setting=SimpleNamespace(use_rich_message=False))),
            ),
        )
        self.service.text = ProfileCardText
        self.service.IKB = ProfileCardIKB(tg_id=123)
        self.service.fsm = SimpleNamespace(
            save_message=AsyncMock(),
            get_message=AsyncMock(return_value=(123, 10)),
            clear_this_state=AsyncMock(),
            set_state=AsyncMock(),
        )
        self.service.bot = SimpleNamespace(delete_message=AsyncMock())
        self.service.answer = AsyncMock(
            return_value=[SimpleNamespace(chat=SimpleNamespace(id=123), message_id=11)],
        )

    async def test_start_caption(self):
        await self.service.ask_caption()
        self.service.fsm.save_message.assert_awaited_once_with(123, 11)
        self.service.fsm.set_state.assert_awaited_once_with(ProfileCardState.caption)

    async def test_valid_caption_is_escaped_and_state_is_cleared(self):
        messages = Mock()
        messages.attach_mock(self.service.answer, 'send')
        messages.attach_mock(self.service.bot.delete_message, 'delete')
        await self.service.enter_caption(' <подпись> ')
        body = self.service.answer.await_args.args[0][0]
        self.assertIn('A &lt; B', body.text)
        self.assertIn('&lt;подпись&gt;', body.text)
        self.assertEqual(messages.mock_calls, [call.send([body]), call.delete(123, 10)])
        self.service.fsm.clear_this_state.assert_awaited_once_with()
        self.service.fsm.set_state.assert_awaited_once_with()

    async def test_invalid_caption_keeps_state(self):
        with self.assertRaises(ProfileCaptionError):
            await self.service.enter_caption('  ')
        self.service.logic.own_card.assert_not_called()
        self.service.answer.assert_not_called()
        self.service.fsm.set_state.assert_not_called()
        self.service.bot.delete_message.assert_not_called()

    async def test_failed_send_keeps_prompt(self):
        self.service.answer.side_effect = RuntimeError('send failed')
        with self.assertRaisesRegex(RuntimeError, 'send failed'):
            await self.service.enter_caption('Подпись')
        self.service.fsm.clear_this_state.assert_not_called()
        self.service.fsm.set_state.assert_not_called()
        self.service.bot.delete_message.assert_not_called()

    async def test_prompt_already_deleted(self):
        self.service.bot.delete_message.side_effect = TelegramBadRequest(
            method=DeleteMessage(chat_id=123, message_id=10),
            message='Bad Request: message to delete not found',
        )
        await self.service.enter_caption('Подпись')
        self.service.answer.assert_awaited_once()
        self.service.fsm.set_state.assert_awaited_once_with()
