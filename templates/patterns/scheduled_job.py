from collections.abc import Awaitable, Callable

from apscheduler.schedulers.asyncio import AsyncIOScheduler


class FeatureWorker:
    job_id = 'telegram_feature_worker'

    def __init__(
        self,
        scheduler: AsyncIOScheduler,
        process_pending: Callable[[], Awaitable[None]],
    ):
        self.scheduler = scheduler
        self.process_pending = process_pending

    def start(self) -> None:
        self.scheduler.add_job(
            self.run,
            trigger='interval',
            minutes=1,
            id=self.job_id,
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    async def run(self) -> None:
        await self.process_pending()
