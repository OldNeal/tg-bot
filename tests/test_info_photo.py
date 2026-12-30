from contextvars import copy_context
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from aiogram.types import InlineKeyboardMarkup

from app.core.schemas import AnswerProfileInfo, AnswerUserBody
from app.service.main import MainService
from app.tg.buttons.main import MainIKB
from app.tg.callback.main import MainInfoPhotoCall, MainInfoTextCall
from app.tg.callback.organ import OrganMemberFromMembersCall
from app.tg.handlers.main import info_photo


class InfoPhotoTests(IsolatedAsyncioTestCase):
    def service(self, profile):
        service = object.__new__(MainService)
        service.logic = SimpleNamespace(info=AsyncMock(return_value=profile))
        profile_user = AnswerUserBody.model_construct(user_id=2)
        markup = MainIKB(123).info(AnswerProfileInfo(user=profile_user))
        service.message = SimpleNamespace(message_id=7, message_thread_id=8, reply_markup=markup, delete=AsyncMock(), photo=None)
        service.callback = SimpleNamespace(answer=AsyncMock())
        service.bot = SimpleNamespace(edit_message_text=AsyncMock())
        service.chat = SimpleNamespace(id=42)
        service.tg_id = 123
        return service

    def test_button_targets_displayed_user_and_owner(self):
        viewer = AnswerUserBody.model_construct(user_id=1)
        owner = AnswerUserBody.model_construct(user_id=2)
        for purpose, expected in ((owner, 2), (None, 1)):
            profile = AnswerProfileInfo(user=viewer, purpose=purpose)
            keyboard = MainIKB(123).info(profile)
            button = next(b for row in keyboard.inline_keyboard for b in row if 'Фото-карточка' in b.text)
            data = MainInfoPhotoCall.unpack(button.callback_data)
            self.assertEqual((data.user_id, data.tg_id, data.is_check), (expected, 123, True))

    async def test_send_rendered_profile_as_png(self):
        profile = object()
        service = self.service(profile)
        with patch('app.service.main.render_info', new_callable=AsyncMock, return_value=b'png') as render:
            await service.info_photo(2)
        service.logic.info.assert_awaited_once_with(user_id=2)
        render.assert_awaited_once_with(profile, bot=service.bot)
        kwargs = service.bot.edit_message_text.await_args.kwargs
        self.assertEqual(kwargs['chat_id'], 42)
        self.assertEqual(kwargs['message_id'], 7)
        self.assertIsNone(kwargs['parse_mode'])
        self.assertEqual(kwargs['rich_message'].blocks[0].photo.media.data, b'png')
        self.assertIn('mit:', str(kwargs['reply_markup']))
        service.message.delete.assert_not_awaited()
        service.callback.answer.assert_awaited_once_with()

    async def test_real_profile_conversion_and_photo_delivery(self):
        owner = AnswerUserBody.model_construct(user_id=2, name='Owner', telegram=None, discord=None)
        profile = AnswerProfileInfo(user=owner)
        service = self.service(profile)
        with patch('app.card.render_player_info', new_callable=AsyncMock, return_value=b'png') as render:
            await service.info_photo(2)
        self.assertEqual(render.await_args.args[0].internal_id, 2)
        self.assertEqual(service.bot.edit_message_text.await_args.kwargs['rich_message'].blocks[0].photo.media.data, b'png')

    async def test_render_failure_allows_retry(self):
        from app.card import CardRenderError
        service = self.service(object())
        with patch('app.service.main.render_info', new_callable=AsyncMock, side_effect=CardRenderError('unavailable')):
            await service.info_photo(2)
        service.bot.edit_message_text.assert_not_awaited()
        service.message.delete.assert_not_awaited()
        self.assertTrue(service.callback.answer.await_args.kwargs['show_alert'])

    async def test_send_failure_keeps_original_menu(self):
        from aiogram.exceptions import TelegramBadRequest
        from aiogram.methods import SendPhoto
        service = self.service(object())
        service.bot.edit_message_text.side_effect = TelegramBadRequest(method=SendPhoto(chat_id=42, photo='file'), message='failed')
        with patch('app.service.main.render_info', new_callable=AsyncMock, return_value=b'png'):
            await service.info_photo(2)
        service.message.delete.assert_not_awaited()
        self.assertTrue(service.callback.answer.await_args.kwargs['show_alert'])

    async def test_text_toggle_preserves_other_buttons_and_target(self):
        viewer = AnswerUserBody.model_construct(user_id=1)
        owner = AnswerUserBody.model_construct(user_id=2, name='Owner')
        profile = AnswerProfileInfo(user=viewer, purpose=owner)
        service = self.service(profile)
        back = OrganMemberFromMembersCall(tg_id=123, user_id=2, page=3, context_ref='members')
        service.message.reply_markup = MainIKB(123).info(
            profile, from_member=True, back_callback=back, can_invite=True,
        )
        before = service.message.reply_markup.model_dump()
        bot = SimpleNamespace(context=copy_context())
        original = InlineKeyboardMarkup.model_validate(before, context={'bot': bot})
        service.message.reply_markup = original
        photo_markup = service.info_toggle_keyboard(to_photo=False, user_id=2)
        self.assertEqual(original.model_dump(), before)
        self.assertEqual(photo_markup.inline_keyboard[-1][0].callback_data, back.pack())
        self.assertTrue(any('Пригласить' in button.text for row in photo_markup.inline_keyboard for button in row))
        service.message.reply_markup = InlineKeyboardMarkup.model_validate(
            photo_markup.model_dump(), context={'bot': bot},
        )
        service.text = service.text_class
        service.answer = AsyncMock()
        await service.info_text(2)
        body = service.answer.await_args.args[0][0]
        self.assertEqual(body.reply_markup.model_dump(), before)
        service.logic.info.assert_awaited_once_with(user_id=2)
        self.assertEqual(MainInfoTextCall.unpack(next(b.callback_data for row in photo_markup.inline_keyboard for b in row if b.callback_data and b.callback_data.startswith('mit:'))).user_id, 2)

    async def test_handler_passes_target(self):
        service = SimpleNamespace(info_photo=AsyncMock())
        await info_photo(None, MainInfoPhotoCall(tg_id=123, user_id=2), service)
        service.info_photo.assert_awaited_once_with(2)
