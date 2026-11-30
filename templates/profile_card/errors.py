from app.exception.base import BotError


class ProfileCaptionError(BotError):
    msg = 'Введите подпись длиной от 1 до {limit} символов'
