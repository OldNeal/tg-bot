import httpx2
from clientele.api.exceptions import APIException

from app.core.schemas import AnswerProfileInfo
from app.tg.text.base import BaseText
from .client import CardRenderError, render_player_info
from .schemas import InfoCardBody, ProfileAchievement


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


async def render_info(profile: AnswerProfileInfo) -> bytes:
    try:
        return await render_player_info(info_body(profile))
    except (APIException, httpx2.HTTPError, httpx2.InvalidURL) as exc:
        raise CardRenderError('Card API недоступен') from exc
