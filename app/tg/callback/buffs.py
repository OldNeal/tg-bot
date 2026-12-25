from hashlib import sha256

from app.tg.callback.base import BaseCall


def buff_token(definition: str) -> str:
    return sha256(definition.encode()).hexdigest()[:16]


class BuffPageCall(BaseCall, prefix='bufp', full_name='buff_page'):
    history: bool = False
    page: int = 0
    part: int = 0
    user_id: int = 0


class BuffCardCall(BaseCall, prefix='bufc', full_name='buff_card'):
    page: int = 0
    token: str
    user_id: int = 0
