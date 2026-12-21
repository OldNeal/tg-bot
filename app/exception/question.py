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
    msg = 'Доступные вопросы закончились'

    @property
    def to_msg(self):
        return f'{self.emodzi} {self.msg}'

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

class QuestionReportExpiredError(BotError):
    msg = 'Жалоба уже отправлена или результат ответа недоступен'

class QuestionReportMutedError(BotError):
    msg = 'Отправка жалоб ограничена ещё на {duration}. Причина: {reason}'

    @property
    def to_msg(self):
        return f'{self.emodzi} {self.msg.format_map(self.kwargs)}'

class QuestionReportMuteDurationError(BotError):
    msg = 'Только владелец бота может устанавливать ограничения дольше 5 часов или изменять такое действующее ограничение'

class QuestionReportMuteInputError(BotError):
    msg = 'Укажите срок ограничения и причину, например 2h Спам жалобами. Причина должна содержать от 1 до 500 символов'

class QuestionReportReasonError(BotError):
    msg = 'Укажите причину жалобы длиной от 1 до 500 символов'

class QuestionModerationReasonError(BotError):
    msg = 'Укажите причину отказа'
