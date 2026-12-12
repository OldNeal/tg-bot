from app.exception.base import BotError


class HistoryInputError(BotError):
    msg = '{detail}'
