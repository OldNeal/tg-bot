from app.validate.stats import LeaderboardKind
from app.service.base import BaseService, AnswerBody
from app.logic.stats import StatsLogic
from app.tg.text.stats import StatsText
from app.tg.buttons.stats import StatsIKB
from app.tg.callback.back_values import StatsBackValues
from app.tg.fsm.state import StatsState
from app.tg.fsm.utils import StatsFSM
from app.tg.text.organ import OrganText
from app.service.organ import QUEST_HISTORY_START
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

class StatsService(BaseService):
    logic_class: type[StatsLogic] = StatsLogic
    logic: StatsLogic
    text_class: type[StatsText] = StatsText
    text: type[StatsText]
    ikb_class: type[StatsIKB] = StatsIKB
    IKB: StatsIKB
    fsm_class: type[StatsFSM] = StatsFSM
    fsm: StatsFSM

    async def all(self, value: str | None = None):
        if value:
            return await self.paths(value=value)
        data = await self.logic.all()
        return await self.answer([
            AnswerBody(
                text=self.text.all(data),
                data=data,
                reply_markup=self.IKB.all(),
            )
        ])

    async def leaderboard(self, kind: LeaderboardKind | None):
        if kind is None:
            return await self.answer([AnswerBody(text=self.text.leaderboards(), reply_markup=self.IKB.leaderboards())])
        data = await self.logic.leaderboard(kind)
        return await self.answer([AnswerBody(
            text=self.text.leaderboard(kind, data), data=data, reply_markup=self.IKB.leaderboard(),
        )])

    async def quest_ranking(self, weeks_ago: int = 0):
        today = datetime.now(ZoneInfo('Europe/Moscow')).date()
        week_start = today - timedelta(days=today.weekday())
        maximum = min(5200, max(0, (week_start - QUEST_HISTORY_START).days // 7))
        weeks_ago = min(max(weeks_ago, 0), maximum)
        data = await self.logic.quest_ranking(weeks_ago)
        return await self.answer([AnswerBody(
            text=OrganText.quest_ranking(data), reply_markup=self.IKB.quest_ranking(weeks_ago, maximum),
        )])

    async def paths(self, value: str | None = None, page: int | None = None, *, search_ref: str | None = None):
        if search_ref is not None:
            value = await self.fsm.recall_search(search_ref)
            if value is None:
                return await self.callback.answer('Поиск устарел. Выполните его заново.', show_alert=True)
        value = value or await self.fsm.get_value('value')
        if value is None:
            return await self.to_enter_path()
        page = page if page is not None else await self.fsm.get_value('page', 0)
        data = await self.logic.search_path(value, page=page)
        max_page = data.page.max
        page = data.page.number
        await self.fsm.update_data(value=value, page=page)
        search_ref = await self.fsm.remember_search(value)
        return await self.answer([
            AnswerBody(
                text=self.text.search(
                    value,
                    data.count,
                    page,
                    max_page,
                ),
                data=data,
                reply_markup=self.IKB.paths(
                    data.paths or [],
                    max_page,
                    page,
                    search_ref,
                    where=StatsBackValues.all
                ),
            )
        ])

    async def to_enter_path(self):
        await self.fsm.set_state(StatsState.search)
        await self.fsm.save_message(self.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.enter_search_value(),
                reply_markup=self.IKB.back(StatsBackValues.all),
            )
        ])

    async def enter_path(self):
        msg0 = await self.fsm.get_message()
        await self.paths(self.message.text, 0)
        await self.fsm.set_state()
        await self.bot.delete_message(*msg0)
        await self.fsm.remove_message()

    async def back_paths(self):
        await self.fsm.remove_value('value')
        return await self.paths()

    async def sequences(self):
        return await self.answer([AnswerBody(text=self.text.sequences(), reply_markup=self.IKB.sequences())])

    async def sequence_beyonders(self, sequence: int | None = None, page: int | None = None):
        if sequence is None:
            sequence = await self.fsm.get_value('sequence')
            if sequence is None:
                return await self.sequences()
        if not -1 <= sequence <= 9:
            return await self.sequences()
        if page is None:
            page = await self.fsm.get_value('sequence_page', 0)
        data = await self.logic.sequence_beyonders(sequence, max(0, page))
        page, max_page = data.page.number, data.page.max
        await self.fsm.update_data(sequence=sequence, sequence_page=page)
        return await self.answer([AnswerBody(
            text=self.text.sequence_beyonders(sequence, data.count, page, max_page), data=data,
            reply_markup=self.IKB.sequence_beyonders(data.beyonders, sequence, page, max_page),
        )])
