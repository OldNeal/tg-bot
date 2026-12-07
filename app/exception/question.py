from app.exception.base import BotError

class AnswerCorrectError(BotError):
    msg = 'Добавьте хотя бы один правильный ответ, каждый с новой строки'

class AnswerInCorrectError(BotError):
    msg = 'Добавьте хотя бы 3 неправильных ответа, каждый с новой строки'  

class QuestionBodyError(BotError):
    msg = 'Текст вопроса не может быть пустым'  

class QuestionDifficultyError(BotError):
    msg = 'Сложность должна быть целым числом от 1 до 10'
    
class QuestionAnswersError(BotError):
    msg = 'Для вопроса нужны минимум 1 правильный и 3 неправильных ответа'  

class QuestionExpiredError(BotError):
    msg = 'Этот вопрос уже недоступен. Запросите случайный вопрос заново'  

class QuestionRandomExhaustedError(BotError):
    status_code = 435
    msg = 'Вопросы по этому фильтру закончились'

    @property
    def to_msg(self):
        return f'{self.emodzi} {self.msg}'

class QuestionRandomFilterInputError(BotError):
    msg = 'Не удалось сохранить значение. {instruction}'
    instructions = {
        'difficulty': 'Введите сложность от 1 до 10 или диапазон, например 3-7.',
        'include': 'Введите не более 500 символов.',
        'exclude': 'Введите не более 500 символов.',
        'correct_count': 'Введите целое число от 1.',
        'incorrect_count': 'Введите целое число от 3.',
    }

    def __init__(self, field: str):
        super().__init__(instruction=self.instructions[field], is_error=False)

    @property
    def to_msg(self):
        return self.msg.format_map(self.kwargs)

class QuestionPrivateChatError(BotError):
    msg = 'Эта функция доступна только в личном чате с ботом'

class QuestionModerationPermissionError(BotError):
    msg = 'Модерировать заявки могут только администраторы группы модерации'

class QuestionAnotherModerationError(BotError):
    msg = 'Создать вопрос может модератор, не создававший его'

class QuestionModerationRequestError(BotError):
    msg = 'Заявка на модерацию недействительна или уже обработана'

class QuestionModerationPendingError(BotError):
    msg = 'У вас уже есть вопрос, ожидающий модерации'

class QuestionModerationReasonError(BotError):
    msg = 'Укажите причину отказа'
