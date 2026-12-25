from app.tg.callback.base import BaseCall


class BuffAdminCall(BaseCall, prefix='badm'):
    ref: str
    action: str
    value: int = 0
