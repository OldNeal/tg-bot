import random

from app.validate.core import AnswerUserBody
from app.tg.text.utils import TextHTML

_DURATION_UNITS = ((86400, 'д'), (3600, 'ч'), (60, 'мин'), (1, 'сек'))

class Templates:
    directory_path = './app/tg/text/templates'

    def __init__(self, *, templates_file_path: str | None = None, templates_file_name: str | None = None, templates: list[str] | None = None):
        self.templates_file_path = templates_file_path
        self.templates_file_name = templates_file_name
        self.templates = templates

    def random(self):
        msgs: list[str] = []
        if self.templates_file_path:
            with open(self.templates_file_path, encoding='UTF_8') as f:
                msgs.extend(f.readlines())
        if self.templates_file_name:
            with open(f'{self.directory_path}/{self.templates_file_name}', encoding='UTF_8') as f:
                msgs.extend(f.readlines())
        if self.templates:
            msgs.extend(self.templates)
        return random.choice(msgs)

class BaseText:
    html = TextHTML

    @staticmethod
    def llm_daily_limit():
        return ('🚫 Дневной лимит ответов исчерпан. Он обновится в 00:00 по московскому времени. '
                'Билет Старого Нила даёт ещё один ответ сегодня.')

    @classmethod
    def format_duration(cls, seconds: int) -> TextHTML:
        parts = []
        for size, unit in _DURATION_UNITS:
            count, seconds = divmod(seconds, size)
            if count:
                parts.append(f'{count} {unit}')
        return cls.html(' '.join(parts) or '0 сек')

    @classmethod
    def duration_info(cls, seconds: int) -> TextHTML:
        title = cls.html('⏳ Длительность').bold() + ' ' + cls.format_duration(seconds)
        lines = [cls.html('Всего в каждой единице').bold()]
        for size, unit in _DURATION_UNITS:
            total = cls.html.float_format(seconds / size, decimals=6).replace('.', ',')
            approximate = '≈ ' if (seconds * 1_000_000) % size else ''
            lines.append(f'{approximate}{total} {unit}')
        return cls.html.joined([title, cls.html.joined(lines).blockquote()])

    @classmethod
    def duration_error(cls, reason: str) -> TextHTML:
        example = cls.html('/duration 2d3h7s').code()
        return cls.html.joined([f'❌ {cls.html(reason).escape()}', f'💡 Пример команды {example}'])

    @classmethod
    def answer_user_name(cls, user: AnswerUserBody) -> str:
        telegram = user.telegram
        return user.name or (telegram.fullname if telegram else None) or (telegram.username if telegram else None) or str(user.user_id)

    @classmethod
    def user_mention(cls, user: AnswerUserBody):
        text = cls.html(cls.answer_user_name(user)).escape()
        return text.openmessage(user.telegram.tg_id) if user.telegram else text

    @classmethod
    def json(self, data: dict, is_rich: bool = True):
        text = self.html.json_format(data, 4).escape()
        if is_rich:
            return self.html.anchor('start-json') + text.pre('json').details(' JSON', text.count('\n') > 10) + self.html('Вверх').href('#start-json')
        return 'JSON' + text.pre('json')

    @classmethod
    def page_text(self, page: int, max_page: int):
        return f'[{page+1}/{max_page} стр.]' if max_page > 1 else ''

    @classmethod
    def private_chat_func(self):
        return '❌ Эта функция доступна только в личном чате с ботом'
