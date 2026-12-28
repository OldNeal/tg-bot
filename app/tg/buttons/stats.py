from aiogram.types import CopyTextButton, InlineKeyboardButton, InlineKeyboardMarkup, DisabledButton

from app.tg.buttons.base import BotIKB, MenuCall, CancelCall
from app.tg.callback.stats import StatsBackCall, StatsLeaderboardCall, StatsSearchPageCall, StatsPathsCall, StatsQuestRankingCall, StatsSequencesCall, StatsSequencePageCall
from app.tg.callback.beyonder import BeyonderListPageCall, BeyonderInfoByIdCall
from app.tg.callback.back_values import StatsBackValues
from app.tg.text.stats import LEADERBOARD_TITLES
from app.tg.text.base import BaseText
from app.validate.core import AnswerPathInfo

class StatsIKB(BotIKB):    
    def back(self, where: str):
        return self.builder.button(text='↩️ Назад', callback_data=StatsBackCall(where=where, tg_id=self.tg_id)).as_markup()

    def all(self):
        self.builder.button(text='🔍 Статистика путей', callback_data=StatsPathsCall(tg_id=self.tg_id))
        self.builder.button(text='🧪 По последовательности', callback_data=StatsSequencesCall(tg_id=self.tg_id))
        self.builder.button(text='🏆 Рейтинги', callback_data=StatsLeaderboardCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def leaderboards(self):
        for kind, title in LEADERBOARD_TITLES.items():
            self.builder.button(text=title, callback_data=StatsLeaderboardCall(kind=kind, tg_id=self.tg_id))
        self.builder.button(text='🎯 Квесты организаций', callback_data=StatsQuestRankingCall(tg_id=self.tg_id))
        self.builder.adjust(2)
        self.builder.row(InlineKeyboardButton(text='↩️ К статистике', callback_data=StatsBackCall(where=StatsBackValues.all, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def leaderboard(self):
        self.builder.button(text='↩️ К рейтингам', callback_data=StatsLeaderboardCall(tg_id=self.tg_id))
        return self.builder.as_markup()

    def quest_ranking(self, weeks_ago: int, max_weeks_ago: int):
        navigation = []
        if weeks_ago < max_weeks_ago:
            navigation.append(InlineKeyboardButton(text='⬅️ Предыдущая неделя', callback_data=StatsQuestRankingCall(
                tg_id=self.tg_id, weeks_ago=weeks_ago + 1).pack()))
        if weeks_ago > 0:
            navigation.append(InlineKeyboardButton(text='➡️ Следующая неделя', callback_data=StatsQuestRankingCall(
                tg_id=self.tg_id, weeks_ago=weeks_ago - 1).pack()))
        if navigation:
            self.builder.row(*navigation)
        self.builder.row(InlineKeyboardButton(
            text='↩️ К рейтингам', callback_data=StatsLeaderboardCall(tg_id=self.tg_id).pack()))
        return self.builder.as_markup()
        
    def paths(self, paths: list[AnswerPathInfo], max_page: int, page: int, search_ref: str, where: str | None = None):
        for path in sorted(paths, key=lambda x: x.path_id):
            self.builder.button(text=path.name, icon_custom_emoji_id=path.custom_emodzi_id, callback_data=BeyonderListPageCall(path_id=path.path_id, page=0, where=StatsBackValues.stats_paths, tg_id=self.tg_id))
        self.builder.adjust(1)
        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(text='⏪', callback_data=StatsSearchPageCall(page=page_back if page_back > 0 else 0, search_ref=search_ref, tg_id=self.tg_id).pack()))
                pages.append(InlineKeyboardButton(text='⬅️', callback_data=StatsSearchPageCall(page=page-1, search_ref=search_ref, tg_id=self.tg_id).pack()))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(text='➡️', callback_data=StatsSearchPageCall(page=page+1, search_ref=search_ref, tg_id=self.tg_id).pack()))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(text='⏩', callback_data=StatsSearchPageCall(page=page_next if page_next < max_page - 1 else max_page - 1, search_ref=search_ref, tg_id=self.tg_id).pack()))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)
        self.builder.row(InlineKeyboardButton(text='🔍 Поискать ещё раз', callback_data=StatsPathsCall(tg_id=self.tg_id).pack()))
        if where:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=StatsBackCall(where=where, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def sequences(self):
        for sequence in range(-1, 10):
            label = '🏵 ВД' if sequence == -1 else f'С{sequence}'
            self.builder.button(text=label, callback_data=StatsSequencePageCall(sequence=sequence, page=0, tg_id=self.tg_id))
        self.builder.adjust(2)
        self.builder.row(InlineKeyboardButton(text='↩️ К статистике', callback_data=StatsBackCall(where=StatsBackValues.all, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def sequence_beyonders(self, beyonders, sequence: int, page: int, max_page: int):
        for data in beyonders:
            if not data.purpose:
                continue
            name = BaseText.answer_user_name(data.purpose)
            path = (data.beyonder.seq_name if sequence == -1 else data.beyonder.path_name) if data.beyonder else None
            suffix = f' — {path[:30]}' if path else ''
            label = f'{name[:64 - len(suffix)]}{suffix}'
            self.builder.button(
                text=label,
                callback_data=BeyonderInfoByIdCall(user_id=data.purpose.user_id, tg_id=self.tg_id, origin='stats_sequence'),
            )
        self.builder.adjust(1)
        navigation = []
        if page > 0:
            navigation.append(InlineKeyboardButton(text='⬅️', callback_data=StatsSequencePageCall(sequence=sequence, page=page-1, tg_id=self.tg_id).pack()))
        if page + 1 < max_page:
            navigation.append(InlineKeyboardButton(text='➡️', callback_data=StatsSequencePageCall(sequence=sequence, page=page+1, tg_id=self.tg_id).pack()))
        if navigation:
            self.builder.row(*navigation)
        self.builder.row(InlineKeyboardButton(text='↩️ К последовательностям', callback_data=StatsSequencesCall(tg_id=self.tg_id).pack()))
        return self.builder.as_markup()
