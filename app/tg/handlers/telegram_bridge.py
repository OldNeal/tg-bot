import asyncio
import base64
import hashlib
import re
from datetime import datetime
from io import BytesIO
from pathlib import PurePath

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import Message, Update
from redis.exceptions import RedisError

from app.logging.base import botlog
from app.redis.store import store


MEDIA_TYPES = {
    'animation': 'mp4', 'video': 'mp4', 'video_note': 'mp4',
    'audio': 'mp3', 'voice': 'ogg', 'document': 'bin',
}


def media_info(message):
    if message.photo:
        return message.photo[-1], 'jpg'
    if message.sticker:
        sticker = message.sticker
        return sticker, 'tgs' if sticker.is_animated else 'webm' if sticker.is_video else 'webp'
    for field, extension in MEDIA_TYPES.items():
        file = getattr(message, field)
        if file:
            return file, extension
    return None, None


def post_text(message):
    if message.text is not None:
        return message.text, message.entities or []
    if message.caption is not None:
        return message.caption, message.caption_entities or []
    text = ''
    if message.poll:
        text = '\n'.join([message.poll.question, *(option.text for option in message.poll.options)])
    if message.location:
        text = f'{message.location.latitude}, {message.location.longitude}'
    if message.venue:
        text = f'{message.venue.title}\n{message.venue.address}\n{text}'
    if message.contact:
        text = f'{message.contact.first_name} {message.contact.last_name or ""}\n{message.contact.phone_number}'
    if message.dice:
        text = f'{message.dice.emoji} {message.dice.value}'
    return text, []


async def prepare_media(bot, message, source_id, limit):
    file, extension = media_info(message)
    if file is None:
        unsupported = message.content_type not in {'text', 'poll', 'contact', 'location', 'venue', 'dice'}
        return None, None, unsupported
    if file.file_size is not None and file.file_size > limit:
        return None, None, True

    identity = hashlib.sha256(file.file_unique_id.encode()).hexdigest()[:20]
    original = PurePath(getattr(file, 'file_name', None) or f'file.{extension}').name
    name = re.sub(r'[^a-zA-Z0-9._-]', '_', original)[-80:]
    name = f'{message.message_id}-{identity}-{name}'
    if message.has_media_spoiler or original.startswith('SPOILER_'):
        name = f'SPOILER_{name}'
    key = store.telegram_bridge.hashs.file(source_id, file.file_unique_id)
    size = file.file_size
    payload = None
    if size is None or not await store.telegram_bridge.has_file(key):
        try:
            buffer = BytesIO()
            await bot.download(file, destination=buffer, timeout=30)
            data = buffer.getvalue()
        except (TelegramAPIError, TimeoutError, OSError) as error:
            botlog.logger.warning('Не удалось скачать вложение для моста Telegram: {}', type(error).__name__)
            return None, None, True
        size = len(data)
        if size > limit:
            return None, None, True
        payload = base64.b64encode(data)
    return {'key': key, 'name': name, 'size': size}, payload, False


def create_telegram_bridge(source_id: int, file_limit: int) -> Router:
    router = Router(name='telegram_bridge')
    limit = min(file_limit, 20 * 1024 * 1024)

    @router.channel_post(F.chat.id == source_id)
    @router.edited_channel_post(F.chat.id == source_id)
    async def enqueue(message: Message, bot: Bot, event_update: Update):
        channel = message.chat.username or f"c/{str(source_id).removeprefix('-100')}"
        date = message.edit_date or message.date
        timestamp = int(date.timestamp()) if isinstance(date, datetime) else int(date)
        text, entities = post_text(message)
        formatting = [entity.model_dump(mode='json', include={
            'type', 'offset', 'length', 'url', 'language',
        }, exclude_none=True) for entity in entities]
        for attempt in range(5):
            try:
                media, payload, omitted = await prepare_media(bot, message, source_id, limit)
                post = {
                    'message_id': message.message_id,
                    'revision': [timestamp, event_update.update_id],
                    'album_id': message.media_group_id,
                    'url': f'https://t.me/{channel}/{message.message_id}',
                    'text': text,
                    'entities': formatting,
                    'media': media,
                    'omitted': omitted,
                }
                await store.telegram_bridge.enqueue(source_id, post, payload)
                return
            except RedisError:
                if attempt == 4:
                    raise
                await asyncio.sleep(2 ** attempt)

    return router
