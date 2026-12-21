"""Convert pending moderation messages to compact notifications.

Run from the project root: python -m scripts.update_question_moderation_messages [--apply]
"""

import argparse
import asyncio
import json

from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter

from config import bot, settings
from app.redis.base import redis_client
from app.tg.buttons.question import QuestionIKB
from app.tg.callback.question import moderation_author_id
from app.tg.text.question import QuestionText


async def run(apply: bool):
    namespaces = {settings.question_create_redis_key or 'question_moderation',
                  settings.question_update_redis_key or 'question_update_moderation',
                  settings.question_report_redis_key or 'question_report_moderation'}
    seen = set()
    failed = 0
    try:
        for namespace in sorted(namespaces):
            async for key in redis_client.scan_iter(match=f'{namespace}:{settings.question_moderation_chat_id}:*'):
                try:
                    payload = json.loads(await redis_client.get(key) or 'null')
                    if not isinstance(payload, dict) or payload.get('status', 'pending') != 'pending':
                        continue
                    author = moderation_author_id(payload)
                    message_id = int(payload['moderation_message_id'])
                    if payload.get('batch_message_id'):
                        continue
                    if message_id in seen:
                        continue
                    seen.add(message_id)
                    if not apply:
                        print(f'Будет обновлено сообщение {message_id}')
                        continue
                    lock = redis_client.lock(
                        f'question_moderation_lock:{settings.question_moderation_chat_id}:{message_id}',
                        timeout=300, blocking_timeout=5,
                    )
                    async with lock:
                        current = json.loads(await redis_client.get(key) or 'null')
                        if not isinstance(current, dict) or current.get('status', 'pending') != 'pending':
                            continue
                        while True:
                            try:
                                await bot.edit_message_text(
                                    chat_id=settings.question_moderation_chat_id,
                                    message_id=message_id,
                                    text=QuestionText.moderation_notification(current),
                                    reply_markup=QuestionIKB(author).moderation_notification(author),
                                )
                                break
                            except TelegramRetryAfter as error:
                                await asyncio.sleep(error.retry_after)
                            except TelegramBadRequest as error:
                                if 'message is not modified' not in error.message.lower():
                                    raise
                                break
                    print(f'Обновлено сообщение {message_id}')
                except Exception as error:
                    failed += 1
                    print(f'Ошибка для записи {key}: {error}')
        print(f'Найдено заявок: {len(seen)}; ошибок: {failed}')
        return 1 if failed else 0
    finally:
        await bot.session.close()
        await redis_client.aclose()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='Изменить сообщения в Telegram')
    raise SystemExit(asyncio.run(run(parser.parse_args().apply)))
