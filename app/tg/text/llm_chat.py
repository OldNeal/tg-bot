from app.tg.text.base import BaseText
from app.tg.text.help import HelpText


class LLMChatText(BaseText):
    @classmethod
    def limit(cls, data, *, group: bool = False):
        if data.unlimited:
            status = '♾️ У вас безлимитные ответы ИИ.'
        else:
            status = f'📊 Осталось ответов сегодня: {data.remaining} из {data.limit}. Использовано: {data.used}.'
        return (f'{status}\nЛимит обновляется в полночь по Москве. '
                'Билет Старого Нила даёт ещё один ответ до конца дня: купите его в магазине и используйте в инвентаре.\n\n'
                f'{cls.prompt(group=group)}')

    @staticmethod
    def prompt(*, group: bool = False):
        if group:
            return ('🤖 Напишите сообщение Старому Нилу. Для следующего вопроса ответьте на сообщение бота, '
                    'обратитесь к нему по имени или используйте /ai.')
        return '🤖 Напишите сообщение Старому Нилу. Для нового диалога отправьте /ai ещё раз.'

    @staticmethod
    def waiting():
        return '🤔 Старый Нил думает…'

    @staticmethod
    def invalid():
        return '❌ Введите сообщение длиной от 1 до 2000 символов.'

    @staticmethod
    def unavailable():
        return '⚠️ Не удалось получить ответ Старого Нила. Попробуйте отправить сообщение ещё раз.'

    @staticmethod
    def stopped():
        return '✅ Диалог со Старым Нилом завершён. Чтобы начать новый, отправьте /ai.'

    @staticmethod
    def response(content: str):
        return HelpText.llm_response(content)
