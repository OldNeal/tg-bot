from time import time

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.logging.base import botlog
from app.redis.group_message import GroupMessageStore
from app.redis.store import store
from config import bot, scheduler


class GroupMessageCleaner:
    def __init__(
        self,
        bot: Bot = bot,
        message_store: GroupMessageStore = store.group_message,
        scheduler: AsyncIOScheduler = scheduler,
    ):
        self.bot = bot
        self.store = message_store
        self.scheduler = scheduler
        self.retry_at = 0.0

    def start(self) -> None:
        self.scheduler.add_job(
            self.delete_pending,
            trigger='interval',
            minutes=1,
            id='telegram_group_message_cleaner',
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    async def delete_pending(self) -> None:
        now = time()
        if now < self.retry_at:
            return
        for member in await self.store.due(self.bot.id, now):
            token = await self.store.claim_due(self.bot.id, member, now)
            if token is None:
                continue
            chat_id, message_id, receiver_user_id = map(int, member.split(':'))
            try:
                if receiver_user_id:
                    await self.bot.delete_ephemeral_message(
                        chat_id=chat_id,
                        receiver_user_id=receiver_user_id,
                        ephemeral_message_id=message_id,
                    )
                else:
                    await self.bot.delete_message(chat_id=chat_id, message_id=message_id)
            except TelegramRetryAfter as error:
                self.retry_at = time() + error.retry_after
                await self.store.release_claim(self.bot.id, member, token)
                return
            except (TelegramBadRequest, TelegramForbiddenError) as error:
                if 'not found' not in error.message.lower():
                    botlog.logger.warning('Telegram отклонил удаление сообщения', member=member, error=str(error))
            except TelegramAPIError as error:
                botlog.logger.warning('Не удалось удалить сообщение в Telegram', member=member, error=str(error))
                await self.store.release_claim(self.bot.id, member, token)
                continue
            await self.store.remove(self.bot.id, member)


group_message_cleaner = GroupMessageCleaner()
