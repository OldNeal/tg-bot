from app.tg.text.base import BaseText


PROMPTS = {
    'user': 'Введите внутренний ID игрока.',
    'date': 'Введите дату и время с часовым поясом, например 2024-01-31T12:00:00+03:00.',
    'old': 'Введите прежний путь и последовательность через двоеточие, например 1:9. Для смертного введите -.',
    'new': 'Введите новый путь и последовательность через двоеточие, например 1:8. Для смертного введите -.',
    'note': 'Введите примечание (до 1000 символов) или - без примечания.',
}


class HistoryEditText(BaseText):
    @staticmethod
    def prompt(field):
        return f'📜 Добавление записи истории\n\n{PROMPTS[field]}'

    @classmethod
    def confirmation(cls, values):
        def sequence(value):
            if value is None:
                return 'смертный'
            return f"путь {value['path_id']}, последовательность {value['number']}"

        date = cls.html(values['date']).escape()
        note = cls.html(values['note'] or '—').escape()
        return (
            f"📜 Добавить запись?\nИгрок: {values['user']}\nДата: {date}\n"
            f"{sequence(values['old'])} → {sequence(values['new'])}\nПримечание: {note}"
        )

    @staticmethod
    def added(record_id):
        return f'✅ Запись истории добавлена (ID {record_id}).'

    cancelled = '✅ Добавление записи отменено.'
