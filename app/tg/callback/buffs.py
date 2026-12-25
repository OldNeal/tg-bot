from app.tg.callback.base import BaseCall


class BuffPageCall(BaseCall, prefix='bufp', full_name='buff_page'):
    history: bool = False
    page: int = 0
    part: int = 0
