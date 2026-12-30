from asyncio import timeout
from io import BytesIO

import httpx2
from aiogram import Bot
from aiogram.exceptions import AiogramError
from aiohttp import ClientError
from clientele.api.exceptions import APIException

from app.core.schemas import AnswerProfileInfo
from app.tg.text.base import BaseText
from .client import CardRenderError, render_player_info
from .schemas import InfoCardBody, ProfileAchievement

MAX_AVATAR_BYTES = 5 * 1024 * 1024


def info_body(profile: AnswerProfileInfo) -> InfoCardBody:
    user = profile.purpose or profile.user
    member = profile.member
    beyonder = profile.beyonder
    body = InfoCardBody(
        name=BaseText.answer_user_name(user),
        internal_id=user.user_id,
        username=user.telegram.username or None if user.telegram else None,
        telegram_id=user.telegram.tg_id if user.telegram else None,
    )
    if member:
        body.organization = member.organ_name or None
        body.rank = member.rank
        body.rank_name = member.rank_name or None
        body.title = member.titul or None
    if beyonder and beyonder.seq is not None:
        if beyonder.seq < 0:
            body.great_old_one = beyonder.seq_name
        else:
            body.path = beyonder.path_name or None
            body.seq_number = beyonder.seq
            body.seq_name = beyonder.seq_name or None
    if profile.achievements:
        body.achievements = [ProfileAchievement(name=item.name) for item in profile.achievements[:3]]
    return body


async def download_avatar(bot: Bot, telegram_id: int) -> bytes | None:
    try:
        async with timeout(5):
            photos = await bot.get_user_profile_photos(user_id=telegram_id, limit=1)
            if not photos.photos or not photos.photos[0]:
                return None
            photo = photos.photos[0][-1]
            if photo.file_size and photo.file_size > MAX_AVATAR_BYTES:
                return None
            with BytesIO() as buffer:
                await bot.download(photo, destination=buffer)
                if buffer.tell() > MAX_AVATAR_BYTES:
                    return None
                return buffer.getvalue() or None
    except (AiogramError, ClientError, TimeoutError, OSError):
        return None


async def render_info(profile: AnswerProfileInfo, *, bot: Bot | None = None) -> bytes:
    body = info_body(profile)
    avatar = await download_avatar(bot, body.telegram_id) if bot and body.telegram_id else None
    try:
        return await render_player_info(body, avatar)
    except (APIException, httpx2.HTTPError, httpx2.InvalidURL) as exc:
        raise CardRenderError('Card API недоступен') from exc
