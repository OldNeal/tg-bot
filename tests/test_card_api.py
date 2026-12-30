import json
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

import httpx2
from aiogram.types import PhotoSize, UserProfilePhotos
from clientele.http.response import Response

from app.card import CardRenderError, info_body, render_info
from app.card.client import client
from app.core.schemas import AnswerProfileInfo, AnswerUserBody, BeyonderInfo, MemberInfo, ProfileAchievement, TelegramBody


class CardApiTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.profile = AnswerProfileInfo(
            user=AnswerUserBody.model_construct(user_id=1),
            purpose=AnswerUserBody.model_construct(user_id=2, name='Игрок'),
        )

    async def test_profile_request(self):
        self.profile.purpose.telegram = TelegramBody(tg_id=123, username='player')
        self.profile.beyonder = BeyonderInfo.model_construct(seq=0, seq_name='Шут', path_name='Шут')
        self.profile.member = MemberInfo.model_construct(organ_name='Клуб', rank=1, rank_name='Глава', titul='Маг')
        self.profile.achievements = [ProfileAchievement.model_construct(name=str(i)) for i in range(4)]
        png = b'\x89PNG\r\n\x1a\n'
        with patch.object(client.config.http_backend, 'send_async_request') as send:
            send.return_value = Response(status_code=200, headers={'content-type': 'image/png'}, content=png, text='')
            self.assertEqual(await render_info(self.profile), png)
        method, url = send.await_args.args
        self.assertEqual(method, 'POST')
        self.assertTrue(url.endswith('/info'))
        data = send.await_args.kwargs['json']
        self.assertFalse(any('avatar' in key for key in data))
        self.assertEqual(data['internal_id'], 2)
        self.assertEqual(data['telegram_id'], 123)
        self.assertEqual(data['username'], 'player')
        self.assertEqual(data['seq_number'], 0)
        self.assertEqual(data['organization'], 'Клуб')
        self.assertEqual(data['achievements'], [{'name': str(i)} for i in range(3)])

    async def test_avatar_and_profile_in_one_request(self):
        self.profile.user.telegram = TelegramBody(tg_id=111)
        self.profile.purpose.telegram = TelegramBody(tg_id=222)
        self.profile.achievements = [ProfileAchievement.model_construct(name='Шаг')]
        small = PhotoSize(file_id='small', file_unique_id='s', width=80, height=80)
        large = PhotoSize(file_id='large', file_unique_id='l', width=640, height=640)
        photos = UserProfilePhotos(total_count=1, photos=[[small, large]])
        bot = SimpleNamespace(
            get_user_profile_photos=AsyncMock(return_value=photos),
            download=AsyncMock(side_effect=lambda photo, destination: destination.write(b'jpeg')),
        )
        png = b'\x89PNG\r\n\x1a\n'
        with patch.object(client.config.http_backend, 'send_async_request') as send:
            send.return_value = Response(status_code=200, headers={'content-type': 'image/png'}, content=png)
            self.assertEqual(await render_info(self.profile, bot=bot), png)
        bot.get_user_profile_photos.assert_awaited_once_with(user_id=222, limit=1)
        self.assertEqual(bot.download.await_args.args[0], large)
        send.assert_awaited_once()
        fields = send.await_args.kwargs['data']
        self.assertEqual(fields['telegram_id'], 222)
        self.assertEqual(fields['internal_id'], 2)
        self.assertEqual(json.loads(fields['achievements']), [{'name': 'Шаг'}])
        self.assertEqual(send.await_args.kwargs['files']['avatar'], ('avatar.jpg', b'jpeg', 'image/jpeg'))

    async def test_missing_or_unavailable_avatar_keeps_json_request(self):
        self.profile.purpose.telegram = TelegramBody(tg_id=222)
        bot = SimpleNamespace(get_user_profile_photos=AsyncMock(), download=AsyncMock())
        png = b'\x89PNG\r\n\x1a\n'
        with patch.object(client.config.http_backend, 'send_async_request') as send:
            send.return_value = Response(status_code=200, headers={'content-type': 'image/png'}, content=png)
            bot.get_user_profile_photos.return_value = UserProfilePhotos(total_count=0, photos=[])
            self.assertEqual(await render_info(self.profile, bot=bot), png)
            bot.get_user_profile_photos.side_effect = TimeoutError()
            self.assertEqual(await render_info(self.profile, bot=bot), png)
        bot.download.assert_not_awaited()
        for request in send.await_args_list:
            self.assertEqual(request.kwargs['json']['telegram_id'], 222)
            self.assertNotIn('files', request.kwargs)

    def test_great_old_one(self):
        self.profile.beyonder = BeyonderInfo.model_construct(seq=-1, seq_name='Древний', path_name='Шут')
        body = info_body(self.profile)
        self.assertEqual(body.great_old_one, 'Древний')
        self.assertIsNone(body.seq_number)
        self.assertIsNone(body.path)

    async def test_invalid_response_and_timeout(self):
        with patch.object(client.config.http_backend, 'send_async_request') as send:
            for status in (200, 503):
                send.return_value = Response(status_code=status, headers={'content-type': 'application/json'}, content=b'{}')
                with self.assertRaises(CardRenderError):
                    await render_info(self.profile)
            send.side_effect = httpx2.ReadTimeout('timeout')
            with self.assertRaises(CardRenderError):
                await render_info(self.profile)
