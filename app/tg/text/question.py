from app.validate.core import (
    AnswerQuestionAnswer,
    AnswerQuestionLimit,
    AnswerQuestionStatistics,
    AnswerUserQuestionStatistics,
    Question,
    QuestionAnswer,
    RatingInfo,
)
from app.tg.text.base import BaseText
from app.tg.text.emodzi import Emodzi


class QuestionText(BaseText):
    @classmethod
    def moderation_notification(cls, data: dict):
        heading = '✏️ Изменение вопроса' if data.get('operation') == 'update' else '📝 Новый вопрос'
        body = str(data['request']['question']['body'])
        return cls.html(heading).bold() + cls.html.separator(n=2) + cls.html(body).escape()

    @classmethod
    def pending_questions_menu(cls):
        return cls.html('❔ Необработанные вопросы').bold() + '\n\nВыберите список заявок или откройте случайную заявку.'

    @classmethod
    def pending_questions(
        cls, payloads: list[dict], moderation_chat_id: int, operation: str,
        *, total: int, start: int, page: int, page_count: int, author: int = 0,
    ):
        title, empty = {
            'mine': ('⏳ Мои вопросы на модерации', 'У вас нет вопросов на модерации.'),
            'update': ('✏️ Изменения вопросов', 'Необработанных заявок нет.'),
            'create': ('➕ Новые вопросы', 'Необработанных заявок нет.'),
        }[operation]
        heading = cls.html(f'{title} ({total} шт.)').bold()
        if author:
            heading += cls.html.separator() + cls.html(f'Автор: {author}').escape()
        if page_count > 1:
            heading += cls.html.separator() + f'Страница {page + 1} из {page_count}'
        if not payloads:
            heading += cls.html.separator(n=2) + empty
        return heading

    @classmethod
    def pending_random(cls, payload: dict, moderation_chat_id: int):
        return cls.html('🎲 Случайная заявка').bold() + cls.html.separator(n=2) + cls.moderation_payload(payload)

    @classmethod
    def pending_random_empty(cls):
        return '❌ По выбранным условиям заявки не найдены'

    @classmethod
    def pending_authors(cls, total: int, page: int, page_count: int):
        text = cls.html(f'👤 Авторы вопросов на модерации ({total})').bold()
        if page_count > 1:
            text += cls.html.separator() + f'Страница {page + 1} из {page_count}'
        if not total:
            text += cls.html.separator(n=2) + 'Необработанных заявок нет.'
        return text

    @classmethod
    def menu(cls):
        return '❔ Меню вопросов'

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
    def leave_quiz(cls, answer: AnswerQuestionAnswer | None):
        return cls.quiz_outcome('❌ Вы не ответили на вопрос', answer)
    
    @classmethod
    def quiz_timeout(cls, answer: AnswerQuestionAnswer):
        return cls.quiz_outcome('❌ Время закончилось', answer)
    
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
        tags = getattr(question, 'tags', None)
        text = '🏷 Теги:'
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
            '📋 Отправьте JSON-объект или массив объектов сообщением либо текстовым файлом '
            'в кодировке UTF-8 (до 2 МБ). Используйте поля '
            '<code>body</code>, <code>correct_answers</code>, '
            '<code>incorrect_answers</code> и необязательным '
            '<code>description</code>. Для каждого вопроса нужен минимум '
            'один правильный и три неправильных ответа. '
            'Вопросы будут отправлены одним сообщением с отдельной карточкой для каждого.'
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
            'Каждый вопрос рассматривается отдельно в общей заявке.'
        )

    @classmethod
    def empty(cls):
        return '❌ Вопросы не найдены'

    @classmethod
    def create_prompt(cls, step: str, current_value=None):
        prompts = {
            'body': '✒️ Введите текст вопроса',
            'description': '📝 Введите описание или отправьте «-», чтобы пропустить',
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
        return cls.html.separator(n=2).join([
            cls.question(question, include_metadata=False),
            cls.rating_line('📈 Рейтинг вопроса', question.rating),
            cls.statistics(statistics, question),
        ])

    @classmethod
    def rating_line(cls, label: str, rating: RatingInfo | None):
        value = cls.html.float_format(rating.value).replace('.', ',') if rating is not None else 'нет данных'
        return cls.html(f'{label} — {value}')

    @classmethod
    def quiz_ratings(cls, question_rating: RatingInfo | None, player_rating: RatingInfo | None):
        return cls.html.separator().join([
            cls.rating_line('📈 Ваш рейтинг', player_rating),
            cls.rating_line('📈 Рейтинг вопроса', question_rating),
        ])

    @classmethod
    def quiz(
        cls, question: Question, answers: list[QuestionAnswer], limit_min: int = 1,
        *, player_rating: RatingInfo | None = None,
    ):
        answer_lines = [
            cls.html(f'{index}. ').bold() + cls.html(answer.body).escape()
            for index, answer in enumerate(answers, start=1)
        ]
        return (
            cls.question(question)
            + cls.html.separator(n=2)
            + cls.quiz_ratings(question.rating, player_rating)
            + cls.html.separator(n=2)
            + cls.html('🎯 Варианты ответа:').bold()
            + cls.html.separator()
            + cls.html.separator().join(answer_lines)
            + cls.html.separator(n=2)
            + cls.html(f'⌛ У вас есть {limit_min} мин., чтобы ответить на вопрос.').bold()
        )

    @classmethod
    def quiz_result(cls, answer: AnswerQuestionAnswer):
        text = (
            f'✅ Правильно, держите {answer.activity_points} {Emodzi.activity_point_emodzi()}'
            if answer.is_correct else '❌ Неправильно'
        )
        return cls.quiz_outcome(text, answer)

    @classmethod
    def quiz_outcome(cls, text: str, answer: AnswerQuestionAnswer | None):
        if answer is None:
            return text
        return cls.html(text) + cls.html.separator(n=2) + cls.quiz_ratings(answer.question.rating, answer.player_rating)

    @classmethod
    def create_confirmation(cls, data: dict):
        return (
            cls.html('📝 Проверьте вопрос перед созданием').bold()
          + cls.html.separator(n=2) + cls.create_text(data) + cls.html.separator()
          + cls.html('✒️ Вы можете изменить любое поле перед созданием.')
          )

    @classmethod
    def similarity_methods(cls, matches):
        methods = {getattr(match, 'method', None) for match in matches}
        labels = [label for method, label in (('ai', 'ИИ-анализ'), ('math', 'математическое сравнение')) if method in methods]
        if None in methods or not labels:
            labels.append('способ не указан')
        return ', '.join(labels)

    @classmethod
    def similar_create_warning(cls, matches, blocked: bool):
        if blocked:
            blocking = [match for match in matches if match.similarity >= 0.9]
            return f'\n\n⚠️ Найден вопрос со сходством 90% или выше ({cls.similarity_methods(blocking)}). Измените текст вопроса, чтобы продолжить.'
        if matches:
            return f'\n\n⚠️ Найдены схожие вопросы ({cls.similarity_methods(matches)}). Проверьте, не повторяется ли ваш вопрос.'
        return ''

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
        if data.get('batch_index'):
            text += cls.html(f"Вопрос №{data['batch_index']} из {data['batch_count']}").bold() + cls.html.separator(n=2)
        text += cls.create_text(request)
        
        status = data.get('status', 'pending')
        if status == 'approved':
            text += cls.html.separator(n=2) + ('✅ Изменения опубликованы' if data.get('operation') == 'update' else '✅ Вопрос создан')
        elif status == 'withdrawn':
            text += cls.html.separator(n=2) + '🗑 Заявка отозвана автором'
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
            if field in ('body', 'description')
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
    def user_statistics(cls, data: AnswerUserQuestionStatistics):
        statistics = data.statistics
        return cls.html('📊 Статистика ваших ответов').bold() + cls.html.separator().join([
            cls.rating_line('📈 Ваш рейтинг', data.rating),
            cls.html(f'🧮 Всего ответов: {statistics.total}'),
            cls.html(f'✅ Правильные: {statistics.correct}'),
            cls.html(f'❌ Неправильные: {statistics.incorrect}'),
            cls.html(f'🎯 Точность: {statistics.accuracy:.1f}%'),
        ]).blockquote()
