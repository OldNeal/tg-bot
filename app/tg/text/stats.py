from datetime import date

from app.core.schemas import AnswerLeaderboard, LeaderboardEntry
from app.validate.stats import LeaderboardKind
from app.tg.text.base import BaseText
from app.validate.core import AnswerAllStats
from app.tg.text.emodzi import Emodzi


LEADERBOARD_TITLES: dict[LeaderboardKind, str] = {
    'orgs': '🤝 Самые активные организации',
    'org_members': '👥 Организации по числу участников',
    'streak': '🔥 Серии активности',
    'authors': '🪶 Авторы недели',
    'questions': '🧩 Самые сложные вопросы',
    'quiz_rating': '🧠 Рейтинг игроков викторины',
    'messages': '💬 Сообщения',
    'message_points': '💬 Очки за сообщения',
    'answer_points': '✅ Очки за ответы',
    'question_author_points': '🪶 Очки за авторство вопросов',
    'activity_points': '💮 Текущие очки действия',
    'total_points': '🏅 Всего очков активности',
    'questions_created': '📝 Созданные вопросы',
    'answers_overall.total': '❔ Всего ответов',
    'answers_overall.correct': '✅ Правильные ответы',
    'answers_overall.incorrect': '❌ Неправильные ответы',
    'answers_overall.longest_streak': '🎯 Рекорд серии правильных ответов',
    'longest_activity_streak': '🔥 Рекорд серии активности',
    'achievement_points_earned': '🏆 Заработанные очки достижений',
}

LEADERBOARD_RULES: dict[LeaderboardKind, str] = {
    'orgs': 'Доля участников с тремя активными днями за неделю. В составе должно быть от пяти участников.',
    'org_members': 'Количество участников организации.',
    'streak': 'Активные дни подряд. Считаются серии, продолжающиеся сегодня или со вчерашнего дня.',
    'authors': 'Число разных игроков, ответивших на вопросы автора за неделю.',
    'questions': 'Вопросы по рейтингу сложности Glicko-2. Начальный рейтинг — 1000.',
    'quiz_rating': 'Игроки по рейтингу викторины Glicko-2. Начальный рейтинг — 1000.',
    'messages': 'Количество сообщений за всё время.',
    'message_points': 'Очки активности за сообщения за всё время.',
    'answer_points': 'Очки активности за ответы за всё время.',
    'question_author_points': 'Очки активности за авторство вопросов за всё время.',
    'activity_points': 'Текущее количество очков действия в инвентаре.',
    'total_points': 'Сумма очков активности за сообщения, ответы и авторство вопросов.',
    'questions_created': 'Количество созданных вопросов за всё время.',
    'answers_overall.total': 'Количество ответов за всё время.',
    'answers_overall.correct': 'Количество правильных ответов за всё время.',
    'answers_overall.incorrect': 'Количество неправильных ответов за всё время.',
    'answers_overall.longest_streak': 'Самая длинная серия правильных ответов за всё время.',
    'longest_activity_streak': 'Самая длинная серия активных дней за всё время.',
    'achievement_points_earned': 'Количество заработанных очков достижений за всё время.',
}


def _number(value: float) -> str:
    if 0 < value < 0.01:
        return 'меньше 0,01'
    return f'{value:.2f}'.rstrip('0').rstrip('.').replace('.', ',')


class StatsText(BaseText):

    @classmethod
    def leaderboards(cls):
        return cls.html('🏆 Топы').bold()

    @classmethod
    def leaderboard_line(cls, kind: LeaderboardKind, entry: LeaderboardEntry) -> str:
        name = ' '.join(entry.name.split()) or f'#{entry.entity_id}'
        if len(name) > 160:
            name = f'{name[:159]}…'
        score = _number(entry.score)
        if kind == 'orgs':
            score = f'{score}% ({entry.count}/{entry.total})'
        elif kind == 'streak':
            score = f'{score} дн. (рекорд {entry.count})'
        return f'{entry.rank}. {cls.html(name).escape()} — {score}'

    @classmethod
    def all(self, data: AnswerAllStats):
        return '📊 Общая статистика' + self.html.joined([
            f'👥 Всего пользователей: {data.users}',
            f'{Emodzi.telegram_icon()} Телеграм-пользователей: {data.tg_users}',
            f'{Emodzi.discord_icon()} Discord-пользователей: {data.ds_users}',
            f'🧪 Всего потусторонних: {data.beyonders}',
            f'🎗️ Всего путей: {data.paths}',
            f'🏵 Всего ВД: {data.gas}',
            f'🎎 Всего участников: {data.members}',
            f'🏛️ Всего организаций: {data.organs}',
            f'❔ Всего вопросов: {data.questions}',
            f'📰 Всего газет: {data.news_papers}',
            f'{Emodzi.activity_point_emodzi()} Заработано: {data.activity_points_all_time}',
        ]).blockquote()
    
    @classmethod
    def search(cls, value: str, count: int, page: int, max_page: int):
        if count == 0:
            return f'❌ По запросу «{cls.html(value).escape()}» ничего не найдено'
        return f'🔎 По запросу «{cls.html(value).escape()}» найдено путей: {count} {cls.page_text(page, max_page)}'

    @classmethod
    def enter_search_value(self):
        return '✒️ Отправьте поисковой запрос'

    @classmethod
    def leaderboard(cls, kind: LeaderboardKind, data: AnswerLeaderboard) -> str:
        title = cls.html(LEADERBOARD_TITLES[kind]).bold()
        details = [LEADERBOARD_RULES[kind]]
        if data.period_start and data.period_end:
            start = date.fromisoformat(data.period_start)
            end = date.fromisoformat(data.period_end)
            details.append(f'📅 {start:%d.%m}–{end:%d.%m.%Y} · МСК')
        entries = [cls.leaderboard_line(kind, entry) for entry in data.entries]
        sections = [title, cls.html.joined(details),
                    cls.html.joined(entries).blockquote() if entries else 'Пока нет данных для рейтинга.']
        return cls.html.joined(sections, sep='\n\n')

    @classmethod
    def sequences(cls):
        return '🧪 Выберите последовательность'

    @classmethod
    def sequence_beyonders(cls, sequence: int, count: int, page: int, max_page: int):
        title = '🏵 Великие Древние' if sequence == -1 else f'🧪 Последовательность {sequence}'
        header = f'{title} {cls.page_text(page, max_page)}'.strip()
        summary = f'Потусторонних: {count}' if count else 'Потусторонних на этой последовательности пока нет.'
        return header + cls.html(summary).blockquote()
