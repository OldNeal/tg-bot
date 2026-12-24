from typing import Literal    

from app.logging.base import botlog

class PythonError:
    msg = '⚠️ Непредвиденная ошибка бота'

class BotError(Exception):
    msg = 'Базовый класс ошибки'
    faq = ''
    emodzi = '❌'
    is_delete_user_message_default = False

    def __init__(self, *args, level: Literal['trace', 'debug', 'info', 'success', 'warning', 'error', 'critical'] = 'warning', is_error: bool = True, is_delete_user_message: bool | None = None, **kwargs):
        self.level = level
        self.args = args
        self.kwargs = kwargs
        self.is_error = is_error
        self.is_delete_user_message = self.is_delete_user_message_default if is_delete_user_message is None else is_delete_user_message
        if is_error:
            super().__init__(*args)
            msg = ' '.join(self.args) if len(self.args) > 0 else self.msg
            getattr(botlog.logger, level)(f"{self.__class__.__name__}, msg: {msg}, kwargs: {self.kwargs}")

    def __str__(self):
        return self.to_msg
    
    @property
    def to_msg(self):
        return f'{self.emodzi} {self.name}: {self.msg.format_map(self.kwargs)}'
     
    @property
    def name(self):
        return self.__class__.__name__

class PermissionError(BotError):
    msg = 'У вас нет доступа'
    emodzi = '❌'

class ALienCallbackError(BotError):
    msg = 'Это не ваша кнопка'
    emodzi = '❌'

class ButtonUnavailableError(BotError):
    msg = 'Кнопка временно недоступна'
    emodzi = '⛓️‍💥'
    is_delete_user_message_default = True

    @property
    def to_msg(self):
        return f'{self.emodzi} {self.msg.format_map(self.kwargs)}'
    
class CommandUnavailableError(ButtonUnavailableError):
    msg = 'Команда временно недоступна'

class RedisError(BotError):
    msg = 'Redis не работает'
    emodzi = '❌'

class CoreError(BotError):
    msg = 'Ошибка в Core'

    def __init__(self, *args, level = 'warning', is_error = True, **kwargs):
        super().__init__(*args, level=level, is_error=is_error, **kwargs)
        self.msg = ' '.join(self.args)

    @property
    def to_msg(self):
        return f'❌ Ошибка Core: {self.msg}'

    @property
    def code(self):
        return self.kwargs.get('status_code')

class CoreTimeoutError(BotError):
    msg = 'Core не работает'
    emodzi = '❌'

class JSONEnterError(BotError):
    msg = 'Вы ввели невалидный JSON'
    emodzi = '❌'

def msg_error(bot_error: BotError | list[BotError]) -> str | list[str]:
    if type(bot_error) == BotError: return bot_error.to_msg()
    elif type(bot_error) == list:
        return [e.to_msg() for e in bot_error]
    else:
        raise AttributeError(f'Error to msg_error, bot error: {bot_error}')
    

def get_sub_exeptions(cls):

    """Рекурсивно получаем все дочерние классы"""
    all_subclasses = []
    
    for subclass in cls.__subclasses__():
        all_subclasses.append(subclass)
        all_subclasses.extend(get_sub_exeptions(subclass))
    
    return all_subclasses

def get_error_faq() -> dict[str, BotError]: 
    error_faq: dict[str, BotError] = {}
    sub_exeptions: list[BotError] = get_sub_exeptions(BotError)
    for error in sub_exeptions:
        error_faq |= {error.code: error}
    return error_faq

