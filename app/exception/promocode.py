from app.exception.base import BotError


class PromoCodeInputError(BotError):
    msg = 'Проверьте ввод: {detail}'


class PromoCodePrivateChatError(BotError):
    msg = 'Эта функция доступна только в личном чате с ботом'


class PromoCodeNotFoundError(BotError):
    msg = 'Промокод не найден. Проверьте код и введите его ещё раз'


class PromoCodeAlreadyExistsError(BotError):
    msg = 'Такой промокод уже существует. Введите другой код'
