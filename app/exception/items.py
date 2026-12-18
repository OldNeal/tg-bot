from app.exception.base import BotError


class ItemUnknownActionError(BotError):
    msg = 'Неизвестная подкоманда, доступные подкоманды: give, take'


class ItemCommandValueError(BotError):
    msg = 'ID предмета и количество должны быть положительными числами'


class ItemCommandStateError(BotError):
    msg = 'Не удалось восстановить меню изменения предмета, откройте карточку заново'


class ItemTransferInputError(BotError):
    msg = 'Введите Telegram ID получателя и количество через пробел, например 123456789 2'


class ItemTransferQuantityError(BotError):
    msg = 'Введите количество предмета целым числом больше нуля'


class ItemQuantityRangeError(BotError):
    msg = 'Введите целое количество от 1 до {maximum}.'


class ItemTransferRecipientError(BotError):
    msg = 'Ответьте на сообщение получателя, перешлите его с открытым автором или выберите поиск по Telegram ID'


class ItemTransferHiddenRecipientError(ItemTransferRecipientError):
    msg = 'Не удалось определить автора пересланного сообщения. Выберите поиск по Telegram ID или другому полю'


class ItemTransferCommandError(BotError):
    msg = 'Используйте /transfer [Telegram_ID [ID_предмета [количество]]]'


class ItemTransferSelectionError(BotError):
    msg = 'Откройте выбор предмета заново командой /transfer'


class ItemLetterTextError(BotError):
    msg = 'Введите текст письма от {minimum} до {maximum} символов.'


class ItemUseUnavailableError(BotError):
    msg = 'Действие недоступно. Откройте карточку предмета заново.'


class ItemUseSelectionError(BotError):
    msg = 'Откройте выбор предмета заново командой /use'


class ItemUseArgumentError(BotError):
    msg = '{reason}'
