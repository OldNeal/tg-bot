from datetime import date
from html import escape

from app.core.schemas import AnswerLeaderboard, LeaderboardEntry
from app.validate.stats import LeaderboardKind
from app.tg.text.base import Templates, BaseText
from app.validate.core import AnswerAllStats, AnswerBeyonderSistemInfo
from app.tg.text.emodzi import Emodzi


LEADERBOARD_TITLES: dict[LeaderboardKind, str] = {
    'orgs': '🤝 Самые активные организации',
    'streak': '🔥 Серии активности',
    'authors': '🪶 Авторы недели',
    'questions': '🧩 Самые сложные вопросы',
    'chess': '♟️ Шахматисты сезона',
}

LEADERBOARD_RULES: dict[LeaderboardKind, str] = {
    'orgs': 'Доля участников с тремя активными днями за неделю. В составе должно быть от пяти участников.',
    'streak': 'Активные дни подряд. Считаются серии, продолжающиеся сегодня или со вчерашнего дня.',
    'authors': 'Число разных игроков, ответивших на вопросы автора за неделю.',
    'questions': 'Доля неправильных первых ответов. Учитываются вопросы с 20 игроками и более.',
    'chess': 'Сезон длится календарный месяц. Победа приносит 1 очко, ничья — ½.',
}


def _number(value: float) -> str:
    if 0 < value < 0.01:
        return 'меньше 0,01'
    return f'{value:.2f}'.rstrip('0').rstrip('.').replace('.', ',')


def _leaderboard_line(kind: LeaderboardKind, entry: LeaderboardEntry) -> str:
    name = ' '.join(entry.name.split()) or f'#{entry.entity_id}'
    if len(name) > 160:
        name = f'{name[:159]}…'
    score = _number(entry.score)
    if kind in ('orgs', 'questions'):
        score = f'{score}% ({entry.count}/{entry.total})'
    elif kind == 'streak':
        score = f'{score} дн. (рекорд {entry.count})'
    elif kind == 'chess':
        score = f'{score} очк. · партий: {entry.total}'
    return f'{entry.rank}. {escape(name)} — {score}'


class StatsText(BaseText):

    @classmethod
    def all(self, data: AnswerAllStats):
        return '📊 Общая статистика' + self.html.joined([
            f'👥 Всего пользователей: {data.users}',
            f'{Emodzi.telegram_icon()} Телеграм-пользователей: {data.tg_users}',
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
        lines = [f'<b>{LEADERBOARD_TITLES[kind]}</b>', LEADERBOARD_RULES[kind]]
        if data.period_start and data.period_end:
            start = date.fromisoformat(data.period_start)
            end = date.fromisoformat(data.period_end)
            lines.append(f'{start:%d.%m}–{end:%d.%m.%Y} · МСК')
        lines.append('')
        lines.extend(_leaderboard_line(kind, entry) for entry in data.entries)
        if not data.entries:
            lines.append('Пока нет данных для рейтинга.')
        if data.personal:
            label = 'Место вашей организации' if kind == 'orgs' else 'Ваше место'
            lines.extend(('', f'<b>{label}</b>', _leaderboard_line(kind, data.personal)))
            if data.gap is not None:
                unit = {'orgs': ' п. п.', 'streak': ' дн.', 'authors': ' чел.', 'chess': ' очк.'}[kind]
                lines.append(f'До следующей позиции · {_number(data.gap)}{unit}')
        return '\n'.join(lines)
