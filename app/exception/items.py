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


class ItemTransferRecipientError(BotError):
    msg = 'Введите Telegram ID получателя, ответьте на его сообщение или перешлите его сообщение с открытым автором'


class ItemTransferHiddenRecipientError(ItemTransferRecipientError):
    msg = 'Не удалось определить автора пересланного сообщения. Введите Telegram ID получателя'


class ItemTransferCommandError(BotError):
    msg = 'Используйте /transfer [Telegram_ID [ID_предмета [количество]]]'


class ItemTransferSelectionError(BotError):
    msg = 'Откройте выбор предмета заново командой /transfer'
