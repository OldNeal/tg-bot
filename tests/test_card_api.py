from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

import httpx2
from clientele.http.response import Response

from app.card import CardRenderError, info_body, render_info
from app.card.client import client
from app.core.schemas import AnswerProfileInfo, AnswerUserBody, BeyonderInfo, MemberInfo, ProfileAchievement


class CardApiTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.profile = AnswerProfileInfo(
            user=AnswerUserBody.model_construct(user_id=1),
            purpose=AnswerUserBody.model_construct(user_id=2, name='Игрок'),
        )

    async def test_profile_request(self):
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
        self.assertEqual(data['seq_number'], 0)
        self.assertEqual(data['organization'], 'Клуб')
        self.assertEqual(data['achievements'], [{'name': str(i)} for i in range(3)])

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
