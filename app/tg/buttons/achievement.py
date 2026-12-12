from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from app.tg.callback.achievement import AchievementBackCall, AchievementCardCall, AchievementCardTokenCall, AchievementPageCall
from app.tg.callback.base import MenuCall
from app.tg.callback.main import MainInfoCall
from app.tg.callback.setting_list import UserListCall
from app.tg.text.achievement import AchievementText
from app.validate.achievement import AchievementOrigin, AchievementSeries, achievement_code_token
from app.validate.setting_list import ACHIEVEMENT_CALLBACK_TAG


class AchievementIKB(BotIKB):
    def collection(
        self, achievements: tuple[AchievementSeries, ...], page: int, page_count: int,
        *, show_all: bool, origin: AchievementOrigin,
    ) -> InlineKeyboardMarkup:
        for achievement in achievements:
            entry = achievement.levels[0]
            custom_emoji = None if achievement.template else entry.custom_emodzi_id
            emoji = achievement.template.emoji if achievement.template else entry.emodzi
            label = achievement.name if custom_emoji else f'{emoji} {achievement.name}'
            if show_all:
                if not achievement.template and not entry.metric.startswith('history.'):
                    progress = achievement.progress_percent
                    progress_label = '🔒' if progress == 0 else AchievementText.progress_percent_label(progress)
                    label = f'{label} · {progress_label}'
                if achievement.has_earned_level:
                    label = f'✅ {label}'
            card = AchievementCardCall(tg_id=self.tg_id, page=page, show_all=show_all,
                                       origin=origin, code=entry.code)
            try:
                callback = card.pack()
            except ValueError:
                callback = AchievementCardTokenCall(
                    tg_id=self.tg_id, page=page, show_all=show_all,
                    origin=origin, code=achievement_code_token(entry.code),
                ).pack()
            self.builder.row(InlineKeyboardButton(
                text=label,
                icon_custom_emoji_id=custom_emoji,
                callback_data=callback,
            ))
        navigation = []
        for label, target in [('⬅️', page - 1), ('➡️', page + 1)]:
            if 0 <= target < page_count:
                navigation.append(InlineKeyboardButton(
                    text=label,
                    callback_data=AchievementPageCall(
                        tg_id=self.tg_id, page=target, show_all=show_all, origin=origin,
                    ).pack(),
                ))
        if navigation:
            self.builder.row(*navigation)
        if show_all:
            back = (
                MenuCall(tg_id=self.tg_id, where='main')
                if origin == AchievementOrigin.MENU
                else AchievementBackCall(tg_id=self.tg_id, where='earned', origin=origin)
            )
            self.builder.row(InlineKeyboardButton(
                text='↩️ Назад',
                callback_data=back.pack(),
            ))
        else:
            self.builder.row(InlineKeyboardButton(
                text='🏆 Все',
                callback_data=AchievementPageCall(tg_id=self.tg_id, show_all=True, origin=origin).pack(),
            ), InlineKeyboardButton(
                text='⚙️ Витрина',
                callback_data=UserListCall(tg_id=self.tg_id, tag=ACHIEVEMENT_CALLBACK_TAG, action='show', entity_id=2 if origin == AchievementOrigin.INFO else 1).pack(),
            ))
            if origin == AchievementOrigin.INFO:
                self.builder.row(InlineKeyboardButton(
                    text='↩️ Назад',
                    callback_data=MainInfoCall(tg_id=self.tg_id, purpose_tg_id=self.tg_id).pack(),
                ))
        return self.builder.as_markup()

    def card(self, page: int, *, show_all: bool, origin: AchievementOrigin) -> InlineKeyboardMarkup:
        return self.builder.button(
            text='↩️ Назад',
            callback_data=AchievementBackCall(
                tg_id=self.tg_id, where='all' if show_all else 'earned', page=page, origin=origin,
            ),
        ).as_markup()
