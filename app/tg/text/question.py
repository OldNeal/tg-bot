from app.validate.core import (
    AnswerQuestion,
    AnswerQuestionLimit,
    AnswerQuestionStatistics,
    Question,
    QuestionAnswer,
    UserQuestionStatistics,
)
from app.tg.text.base import BaseText
from app.tg.text.emodzi import Emodzi
from app.validate.question import QuestionRandomFilters


class QuestionText(BaseText):
    random_filter_prompts = {
        'difficulty': 'Введите сложность от 1 до 10 или диапазон, например 3-7. Для любой сложности отправьте «-».',
        'include': 'Введите фрагменты, каждый с новой строки. Все они должны встречаться в тексте вопроса, описании или тегах. Для очистки отправьте «-».',
        'exclude': 'Введите фрагменты, каждый с новой строки. Вопрос будет исключён, если хотя бы один встретится в тексте вопроса, описании или тегах. Для очистки отправьте «-».',
    }

    @classmethod
    def pending_questions_menu(cls):
        return cls.html('❔ Необработанные вопросы').bold() + '\n\nВыберите список заявок: создания или изменения.'

    @classmethod
    def pending_questions(
        cls, payloads: list[dict], moderation_chat_id: int, operation: str,
        *, total: int, start: int, page: int, page_count: int,
    ):
        lines = []
        for index, payload in enumerate(payloads, start=start + 1):
            question = payload['request']['question']['body']
            if len(question) > 180:
                question = question[:179] + '…'
            line = cls.html(f'{index}. {question}').escape()
            if operation == 'mine':
                label = 'Изменение' if payload.get('operation') == 'update' else 'Новый вопрос'
                line += f' — {label}'
            else:
                line = line.message_href(int(payload['moderation_message_id']), chat_id=moderation_chat_id)
            lines.append(line)
        title, empty = {
            'mine': ('⏳ Мои вопросы на модерации', 'У вас нет вопросов на модерации.'),
            'update': ('✏️ Изменения вопросов', 'Необработанных заявок нет.'),
            'create': ('➕ Создания вопросов', 'Необработанных заявок нет.'),
        }[operation]
        heading = cls.html(f'{title} ({total} шт.)').bold()
        if page_count > 1:
            heading += cls.html.separator() + f'Страница {page + 1} из {page_count}'
        return heading + cls.html.separator(n=2).join(lines or [empty]).blockquote(expandable=True)

    @classmethod
    def menu(cls):
        return '❔ Меню вопросов'

    @classmethod
    def random_filters(cls, filters: QuestionRandomFilters):
        difficulty = 'любая'
        if filters.difficulty is not None:
            difficulty = str(filters.difficulty)
        elif filters.min_difficulty is not None and filters.max_difficulty is not None:
            difficulty = f'{filters.min_difficulty}–{filters.max_difficulty}'
        return cls.html(
            '🎲 Случайный вопрос\n\n'
            f'Сложность: {difficulty}\n'
            f'Включить: {", ".join(filters.include or []) or "—"}\n'
            f'Исключить: {", ".join(filters.exclude or []) or "—"}'
        ).escape()

    @classmethod
    def limits(cls, data: AnswerQuestionLimit):
        return '❔ Лимиты ответов на вопросы' + cls.html.separator().join([
            (
                f'➕ Использовано ответов: {data.used} / {data.limit}'
                if data.remaining > 0
                else '😢 Исчерпан лимит ответов на вопросы'
            ),
            '⛅ Лимиты сбрасываются каждый день',
        ]).blockquote()

    @classmethod
    def leave_quiz(cls):
        return '❌ Вы не отвкетили на вопрос'
    
    @classmethod
    def quiz_timeout(cls):
        return '❌ Время закончилось'
    
    @classmethod
    def unknown_subcommand(cls, subcommand: str):
        return cls.html('❌ Неизвестная подкоманда: ') + cls.html(subcommand).escape()

    @classmethod
    def question(cls, question: Question, include_metadata: bool = True):
        sections = [cls.html('❔ ') + cls.html(question.body).escape()]
        if question.description:
            sections.append(
                cls.html('📜 Описание')
                + cls.html.separator()
                + cls.html(question.description).escape().blockquote(True)
            )
        if include_metadata:
            sections.append(cls.question_metadata(question))
        return cls.html.separator(n=2).join(sections)

    @classmethod
    def question_metadata(cls, question: Question):
        difficulty = getattr(question, 'difficulty', None)
        tags = getattr(question, 'tags', None)
        text = f'⚖️ Сложность: {difficulty if difficulty is not None else "не указана"}'
        text += cls.html.separator(n=2) + '🏷 Теги:'
        if tags:
            text += cls.html.separator() + cls.html('\n').join([cls.html(tag).escape() for tag in tags]).blockquote(True)
        else:
            text += ' ❌'
        return text

    @classmethod
    def question_list(cls, count: int, page: int, max_page: int):
        return f'📝 Ваши вопросы ({count} шт.) {cls.page_text(page, max_page)}'

    @classmethod
    def created(cls):
        return '➕ Вопрос создан'

    @classmethod
    def sent_to_moderation(cls):
        return '✅ Заявка отправлена на модерацию. Результат придёт в личный чат с ботом.'

    @classmethod
    def json_create_prompt(cls):
        return (
            '📋 Отправьте JSON-объект или массив объектов с полями '
            '<code>body</code>, <code>correct_answers</code>, '
            '<code>incorrect_answers</code> и необязательным '
            '<code>description</code>. Для каждого вопроса нужен минимум '
            'один правильный и три неправильных ответа. '
            'Каждый вопрос будет отправлен модераторам отдельной заявкой.'
            + cls.html.separator(n=2)
            + '<code>{"body":"Вопрос?","description":"Описание",'
            '"correct_answers":["Да"],"incorrect_answers":["Нет","Возможно","Не знаю"]}</code>'
        )

    @classmethod
    def json_create_error(cls, message: str):
        return cls.html('❌ ').bold() + cls.html(message).escape()

    @classmethod
    def json_create_result(cls, count: int):
        return (
            f'✅ Отправлено вопросов на модерацию: {count}. '
            'Каждый вопрос рассматривается отдельно.'
        )

    @classmethod
    def empty(cls):
        return '❌ Вопросы не найдены'

    @classmethod
    def create_prompt(cls, step: str, current_value=None):
        prompts = {
            'body': '✒️ Введите текст вопроса',
            'description': '📝 Введите описание или отправьте «-», чтобы пропустить',
            'difficulty': '⚖️ Введите сложность целым числом от 1 до 10',
            'tags': '🏷 Введите теги, каждый с новой строки, или отправьте «-», чтобы пропустить',
            'correct': '✅ Введите правильные варианты ответа, каждый с новой строки',
            'incorrect': '❌ Введите неправильные варианты ответа, каждый с новой строки',
        }
        step = {
            'correct_answers': 'correct',
            'incorrect_answers': 'incorrect',
        }.get(step, step)
        text = prompts[step]
        if current_value:
            if isinstance(current_value, list):
                current_value = cls.html.separator().join(current_value)
            text = (
                cls.html(text)
                + cls.html.separator(n=2)
                + 'Текущее значение:'
                + cls.html.separator()
                + cls.html(str(current_value)).escape()
            )
        return cls.html(text)

    @classmethod
    def statistics(cls, data: AnswerQuestionStatistics, question: Question):
        lines = []
        for answer in data.answers:
            percent = (
                answer.count / data.statistics.total * 100
                if data.statistics.total
                else 0
            )
            lines.append(
                cls.html(answer.body).escape()
                + f': {answer.count} ({percent:.1f}%)'
            )
        return (
            cls.question_metadata(question)
            + cls.html.separator(n=2)
            + cls.html(f'🧮 Всего ответов на вопрос: {data.statistics.total}')
            + cls.html.separator(n=2)
            + cls.html('📊 Статистика ответов')
            + cls.html.separator().join(lines).blockquote()
        )

    @classmethod
    def question_card(cls, question: Question, statistics: AnswerQuestionStatistics):
        return f'{cls.question(question, include_metadata=False)}{cls.html.separator(n=2)}{cls.statistics(statistics, question)}'

    @classmethod
    def quiz(cls, question: Question, answers: list[QuestionAnswer], limit_min: int = 1):
        answer_lines = [
            cls.html(f'{index}. ').bold() + cls.html(answer.body).escape()
            for index, answer in enumerate(answers, start=1)
        ]
        return (
            cls.question(question)
            + cls.html.separator(n=2)
            + cls.html('🎯 Варианты ответа:').bold()
            + cls.html.separator()
            + cls.html.separator().join(answer_lines)
            + cls.html.separator(n=2)
            + cls.html(f'⌛ У вас есть {limit_min} мин., чтобы ответить на вопрос.').bold()
        )

    @classmethod
    def quiz_result(
        cls,
        is_correct: bool,
        activity_points: int = 0
    ):
        return f'✅ Правильно, держите {activity_points} {Emodzi.activity_point_emodzi()}' if is_correct else '❌ Неправильно'

    @classmethod
    def create_confirmation(cls, data: dict):
        return (
            cls.html('📝 Проверьте вопрос перед созданием').bold()
          + cls.html.separator(n=2) + cls.create_text(data) + cls.html.separator()
          + cls.html('✒️ Вы можете изменить любое поле перед созданием.')
          )

    @classmethod
    def edit_confirmation(cls, data: dict):
        return cls.html('📝 Проверьте изменения вопроса').bold() + cls.html.separator(n=2) + cls.create_text(data)

    @classmethod
    def create_text(cls, data: dict):
        description = data.get('description')
        correct_answers = cls.html.to_list(
            [str(cls.html(answer).escape()) for answer in data['correct_answers']],
            type='bullet',
        )
        incorrect_answers = cls.html.to_list(
            [str(cls.html(answer).escape()) for answer in data['incorrect_answers']],
            type='bullet',
        )
        return cls.html.separator().join([
            cls.html('❔ ') + cls.html(data['body']).escape().code() + cls.html.separator(),
            cls.html('📜 Описание:') + (cls.html(description).escape().code().blockquote() if description else cls.html(' ❌') + cls.html.separator()),
            cls.html(f"⚖️ Сложность: {data.get('difficulty') if data.get('difficulty') is not None else 'не указана'}") + cls.html.separator(),
            cls.html('🏷 Теги:') + (
                cls.html('\n').join([cls.html(tag).escape() for tag in data.get('tags') or []]).blockquote(True)
                if data.get('tags') else cls.html(' ❌')
            ),
            cls.html('✅ Правильные варианты:') + correct_answers.code().blockquote(True),
            cls.html('❌ Неправильные варианты:') + incorrect_answers.code().blockquote(True),
        ])

    @classmethod
    def moderation_payload(cls, data: dict):
        request = data['request']['question']
        text = ''
        heading = '✏️ Изменение вопроса от ' if data.get('operation') == 'update' else '📝 Новый вопрос от '
        if not data.get('is_anonim', False):
            text = (
            cls.html(heading)
            + cls.html(data.get('author_name', 'Пользователь'))
            .escape()
            .openmessage(int(data['author_tg_id'])))
        else:
            text = cls.html('✏️ Изменение вопроса' if data.get('operation') == 'update' else '📝 Новый вопрос')
        text += cls.html.separator(n=2)
        text += cls.create_text(request)
        
        status = data.get('status', 'pending')
        if status == 'approved':
            text += cls.html.separator(n=2) + ('✅ Изменения опубликованы' if data.get('operation') == 'update' else '✅ Вопрос создан')
        elif status == 'rejected':
            text += (
                cls.html.separator(n=2)
                + '🗑 Вопрос отклонён. Причина: '
                + cls.html(data['reason']).escape()
            )
        return text

    @classmethod
    def moderation_edit_prompt(cls, field: str, current_value):
        labels = {
            'body': 'текст вопроса',
            'description': 'описание (или «-», чтобы очистить)',
            'difficulty': 'сложность от 1 до 10',
            'tags': 'теги, каждый с новой строки (или «-», чтобы очистить)',
            'correct_answers': 'правильные ответы, каждый с новой строки',
            'incorrect_answers': 'неправильные ответы, каждый с новой строки',
        }
        value = (
            cls.html.separator(n=2)
            + 'Текущее значение:'
            + cls.html.separator()
            + cls.html(str(current_value if current_value is not None else '❌'))
            .escape()
            .blockquote()
            if field in ('body', 'description', 'difficulty')
            else cls.html.separator(n=2)
            + 'Текущие варианты:'
            + cls.html.separator()
            + cls.html('\n').join([cls.html(str(item)).escape() for item in (current_value or ['❌'])]).blockquote()
        )
        return cls.html(
            f'✒️ Отправьте новое {labels[field]} отдельным сообщением в группе.'
        ) + value

    @classmethod
    def moderation_reason_prompt(cls):
        return '✒️ Отправьте причину отказа отдельным сообщением в группе.'

    @classmethod
    def moderation_author_approved(cls, question: str, activity_points: int):
        message = f'✅ Ваш вопрос "{cls.html(question).escape()}" прошёл модерацию и создан.'
        if activity_points:
            return f'{message} Вы получили {activity_points} {Emodzi.activity_point_emodzi()}'
        return f'{message} Награда за правильные ответы других игроков будет накапливаться до выплаты.'

    @classmethod
    def moderation_author_updated(cls, question: str):
        return f'✅ Изменения вопроса «{cls.html(question).escape()}» прошли модерацию и опубликованы.'

    @classmethod
    def moderation_author_rejected(cls, question: str, reason: str):
        return cls.html(f'❌ Ваш вопрос "{cls.html(question).escape()}" отклонён. Причина: {cls.html(reason).escape()}')

    @classmethod
    def user_statistics(cls, statistics: UserQuestionStatistics):
        return cls.html('📊 Статистика ваших ответов').bold() + cls.html.separator().join([
            cls.html(f'🧮 Всего ответов: {statistics.total}'),
            cls.html(f'✅ Правильные: {statistics.correct}'),
            cls.html(f'❌ Неправильные: {statistics.incorrect}'),
            cls.html(f'🎯 Точность: {statistics.accuracy:.1f}%'),
        ]).blockquote()
