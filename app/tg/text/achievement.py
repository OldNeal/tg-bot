from app.core.schemas import AchievementProgress, AchievementRarity
from app.tg.text.base import BaseText
from app.tg.text.emodzi import Emodzi
from app.validate.achievement import AchievementSeries, AchievementTemplate


RARITY_NAMES = {
    AchievementRarity.COMMON: 'Обычное',
    AchievementRarity.UNCOMMON: 'Необычное',
    AchievementRarity.RARE: 'Редкое',
    AchievementRarity.EPIC: 'Эпическое',
    AchievementRarity.LEGENDARY: 'Легендарное',
    AchievementRarity.MYTHICAL: 'Мифическое',
    AchievementRarity.TRANSCENDENT: 'Трансцендентное',
}


class AchievementText(BaseText):
    @classmethod
    def _reward(cls, level: AchievementProgress) -> str:
        points = level.earned_points if level.earned_points is not None else level.points
        currency = level.points_item
        currency_name = cls.html(currency.name if currency else 'Очки достижений').escape()
        currency_emoji = cls.html((currency.emodzi if currency else None) or '🏅').escape()
        if currency and currency.custom_emodzi_id:
            currency_emoji = currency_emoji.emoji(cls.html(currency.custom_emodzi_id).escape())
        reward = f'🎁 Награда: {currency_emoji} {currency_name} × {points}'
        resources = [level.resource_reward] if level.resource_reward is not None else []
        resources.extend(level.additional_rewards or ())
        for resource in resources:
            item = resource.item
            fallback = Emodzi.activity_point_emodzi() if resource.item_tag == 'activity_point' else '📦'
            emoji = cls.html((item.emodzi if item else None) or fallback).escape()
            if item and item.custom_emodzi_id:
                emoji = emoji.emoji(cls.html(item.custom_emodzi_id).escape())
            name = cls.html(item.name if item else resource.item_tag).escape()
            reward += f', {emoji} {name} × {resource.quantity}'
        return reward

    @staticmethod
    def progress_percent_label(percent: float) -> str:
        return '<1%' if 0 < percent < 1 else f'{int(percent)}%'

    @classmethod
    def _progress(cls, level: AchievementProgress, percent: float) -> str:
        percent_label = cls.html(cls.progress_percent_label(percent)).escape()
        return f'📊 Прогресс: {level.current_value} / {level.threshold} ({percent_label})'

    @classmethod
    def _single_card(cls, title: str, series: AchievementSeries) -> str:
        achievement = series.levels[0]
        rarity = RARITY_NAMES[achievement.rarity]
        earned = achievement.earned_at is not None
        status = '✅ Получено' if earned else 'Не получено'
        description = cls.html(achievement.description).escape()
        details = [f'{rarity} · {status}', description]
        if not earned and achievement.threshold > 1:
            details.append(cls._progress(achievement, series.progress_percent))
        details.append(cls._reward(achievement))
        body = cls.html.joined(details).blockquote()
        return f'{title}\n\n{body}'

    @classmethod
    def card(cls, series: AchievementSeries) -> str:
        entry = series.levels[0]
        if series.template:
            title = cls.html(f'{series.template.emoji} {series.name}').escape().bold()
            description = (
                'За каждый путь награду получает игрок, первым достигший на нём нулевой последовательности.'
                if series.template == AchievementTemplate.PATH else
                'За каждого Великого Древнего награду получает игрок, первым ставший им.'
            )
            return f'{title}\n\n{description}'
        emoji = cls.html(entry.emodzi).escape().emoji(
            cls.html(entry.custom_emodzi_id).escape() if entry.custom_emodzi_id else None,
        )
        title = cls.html(f'{emoji} {cls.html(series.name).escape()}').bold()
        if len(series.levels) == 1:
            return cls._single_card(title, series)

        sections = [title]
        next_number = next(
            (number for number, level in enumerate(series.levels, 1) if level.earned_at is None),
            None,
        )
        if next_number is None:
            sections.append('Все уровни получены.')

        for number, level in enumerate(series.levels, 1):
            if level.earned_at is None and number != next_number:
                continue
            rarity = RARITY_NAMES[level.rarity]
            description = cls.html(level.description).escape()
            if number == next_number:
                label = f'🎯 Следующий уровень {number} · {rarity}'
                status = cls._progress(level, series.progress_percent)
            else:
                label = f'🏅 Уровень {number} · {rarity}'
                status = '✅ Получен'
            heading = cls.html(label).bold()
            body = cls.html.joined([description, status, cls._reward(level)]).blockquote()
            section = f'{heading}\n{body}'
            sections.append(section)
        return '\n\n'.join(sections)

    @classmethod
    def collection(
        cls, page: int, page_count: int, *, show_all: bool,
    ) -> str:
        title = '🏆 Все достижения' if show_all else '🏆 Полученные достижения'
        heading = cls.html(title).bold()
        if page_count == 0:
            empty = 'Достижения пока недоступны.' if show_all else 'У вас пока нет полученных достижений.'
            return f'{heading}\n\n{empty}'
        if page_count > 1:
            heading = f'{heading}\nСтраница {page + 1} из {page_count}'
        return heading
