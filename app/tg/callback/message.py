from app.tg.callback.base import BaseCall


class NotificationReadCall(BaseCall, prefix='nr', full_name='notification_read'):
    pass


class NotificationDisableCall(BaseCall, prefix='nd', full_name='notification_disable'):
    pass
