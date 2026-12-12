from collections import defaultdict

from app.core.schemas import AchievementProgress
from app.logic.achievement import AchievementLogic
from app.service.base import BaseService
from app.tg.buttons.achievement import AchievementIKB
from app.tg.text.achievement import AchievementText
from app.validate.achievement import AchievementOrigin, AchievementSeries, AchievementTemplate, achievement_code_token
from app.validate.tg import AnswerBody


class AchievementService(BaseService):
    logic_class = AchievementLogic
    logic: AchievementLogic
    ikb_class = AchievementIKB
    IKB: AchievementIKB
    text_class = AchievementText
    text: type[AchievementText]

    async def _series(self, *, group_templates: bool = True) -> list[AchievementSeries]:
        collection = await self.logic.collection()
        by_metric: dict[str | AchievementTemplate, list[AchievementProgress]] = defaultdict(list)
        for entry in collection:
            template = AchievementTemplate.from_code(entry.code) if group_templates else None
            by_metric[template or entry.metric].append(entry)
        return [
            AchievementSeries(
                tuple(sorted(levels, key=lambda entry: entry.threshold)),
                template=key if isinstance(key, AchievementTemplate) else None,
            )
            for key, levels in by_metric.items()
        ]

    async def collection(
        self, page: int = 0, *, show_all: bool = False, origin: AchievementOrigin = AchievementOrigin.COMMAND,
    ):
        data = await self.logic.collection_page(page, show_all, origin == AchievementOrigin.INFO)
        page, page_count = data.page, data.pages
        entries = [AchievementSeries(tuple(levels), AchievementTemplate(template) if template else None)
                   for levels, template in zip(data.series, data.templates, strict=True)]
        return await self.answer([
            AnswerBody(
                text=self.text.collection(page, page_count, show_all=show_all),
                reply_markup=self.IKB.collection(entries, page, page_count, show_all=show_all, origin=origin),
            )
        ])

    async def card(self, code: str, page: int, *, show_all: bool, origin: AchievementOrigin):
        template = AchievementTemplate.from_code(code)
        if template and show_all:
            series = next((entry for entry in await self._series() if entry.template == template), None)
        else:
            levels = await self.logic.card_levels(code)
            series = AchievementSeries(tuple(sorted(levels, key=lambda entry: entry.threshold))) if levels else None
        return await self.answer([
            AnswerBody(
                text=self.text.card(series) if series else 'Это достижение больше недоступно.',
                reply_markup=self.IKB.card(page, show_all=show_all, origin=origin),
            )
        ])

    async def card_by_token(self, token: str, page: int, *, show_all: bool, origin: AchievementOrigin):
        entries = await self.logic.collection()
        matches = [entry.code for entry in entries if achievement_code_token(entry.code) == token]
        if len(matches) == 1:
            return await self.card(matches[0], page, show_all=show_all, origin=origin)
        return await self.answer([AnswerBody(
            text='Это достижение больше недоступно.',
            reply_markup=self.IKB.card(page, show_all=show_all, origin=origin),
        )])
