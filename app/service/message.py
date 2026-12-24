from functools import partial
from html import escape
from time import monotonic, time

from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramNetworkError,
    TelegramNotFound,
    TelegramRetryAfter,
    TelegramServerError,
)
from aiogram.methods import SendMessage
from aiogram.types import LinkPreviewOptions
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from redis.exceptions import LockError

from app.logging.base import botlog
from app.redis.account_link import AccountLinkStore
from app.redis.message import MessageStore
from app.redis.store import store
from app.service.base import BaseService
from app.tg.buttons.account_link import AccountLinkIKB
from app.tg.buttons.message import NotificationIKB
from app.tg.text.account_link import AccountLinkText
from app.tg.text.message import MessageText
from app.validate.tg import Answer
from config import bot, scheduler, settings


class MessageSender:
    job_id = 'telegram_message_sender'

    def __init__(
        self,
        bot: Bot = bot,
        message_store: MessageStore = store.message,
        scheduler: AsyncIOScheduler = scheduler,
        account_link_store: AccountLinkStore = store.account_link,
    ):
        self.bot = bot
        self.store = message_store
        self.account_links = account_link_store
        self.scheduler = scheduler
        self.settings = settings
        self.retry_at = 0.0

        hashs = self.store.hashs
        self.notifications = {
            hashs.ACHIEVEMENT: ('telegram_notifications_enabled', MessageText.achievement),
            **{
                hashs.MADNESS.format(action=action): (
                    'telegram_notifications_enabled', partial(MessageText.madness, action),
                )
                for action in ('warning', 'threshold', 'protection_end', 'loss')
            },
            hashs.LIMIT_EXHAUSTED: ('telegram_notify_limits', MessageText.limit_exhausted),
            hashs.GET_ACTIVITY_POINT: ('telegram_notify_activity_points', MessageText.activity_points),
            hashs.item('give'): ('telegram_notify_item_give', partial(MessageText.item, 'give')),
            hashs.item('take'): ('telegram_notify_item_take', partial(MessageText.item, 'take')),
            hashs.item('transfer'): ('telegram_notify_item_transfer', MessageText.item_transfer),
            hashs.item('letter'): ('telegram_notify_item_transfer', MessageText.item_letter),
            **{
                hashs.organ(action): ('telegram_notify_organ', partial(MessageText.organ, action))
                for action in ('rank', 'titul', 'kick', 'give', 'announcement')
            },
        }

    def start(self) -> None:
        self.scheduler.add_job(
            self.send_pending,
            trigger='interval',
            minutes=1,
            id=self.job_id,
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    @staticmethod
    def notification_kind(key: str) -> str:
        kind, _, suffix = key.rpartition(':')
        if suffix == 'fallback':
            kind, _, suffix = kind.rpartition(':')
        return kind if len(suffix) == 32 and all(c in '0123456789abcdef' for c in suffix) else key

    async def send_account_link(self, delivery_key: str, payload: dict[str, str]) -> None:
        request_id = delivery_key.rsplit(':', 1)[-1]
        requests = self.account_links
        try:
            async with requests.lock_delivery(request_id):
                request = await requests.pending_delivery(delivery_key, request_id)
                if request is None:
                    return

                tg_id = int(payload['tg_id'])
                keyboard = AccountLinkIKB(tg_id).invitation(request_id)
                try:
                    await self.bot(
                        SendMessage(
                            chat_id=tg_id,
                            text=AccountLinkText.invitation(payload),
                            parse_mode=ParseMode.HTML,
                            reply_markup=keyboard,
                            link_preview_options=LinkPreviewOptions(is_disabled=False),
                        ),
                        request_timeout=15,
                    )
                except (TelegramForbiddenError, TelegramBadRequest, TelegramNotFound) as error:
                    botlog.logger.warning(
                        'Telegram отклонил приглашение к привязке аккаунта',
                        key=delivery_key,
                        chat_id=tg_id,
                        reason=error.message,
                    )
                    failed = True
                else:
                    failed = False
                await requests.acknowledge_delivery(delivery_key, request_id, request, failed=failed)
        except LockError:
            return

    def notification_texts(self, key: str, kind: str, payload: dict[str, str]) -> list[str]:
        if not self.settings.telegram_notifications_enabled:
            return []

        hashs = self.store.hashs
        if hashs.is_activity_points(kind):
            kind = hashs.GET_ACTIVITY_POINT
        notification = self.notifications.get(kind)
        if notification is None:
            botlog.logger.warning('Неизвестный тип Telegram-уведомления', key=key)
            return []

        setting, render = notification
        if not getattr(self.settings, setting):
            return []

        texts = [MessageText.with_discord_warning(render(payload), payload)]
        if kind == hashs.item('letter') and len(payload['text']) > 3800 and payload.get('telegram_queued') != '1':
            header = render({**payload, 'text': ''}).rstrip()
            texts = [MessageText.with_discord_warning(header, payload), escape(payload['text'])]
        return texts

    async def send_notification(self, key: str, kind: str, payload: dict[str, str]) -> None:
        texts = self.notification_texts(key, kind, payload)
        if texts:
            await self.deliver(texts, [(key, payload)])

    async def deliver(self, texts: list[str], entries: list[tuple[str, dict[str, str]]]) -> None:
        key, payload = entries[0]
        tg_id = int(payload['tg_id'])
        keyboard = NotificationIKB(tg_id).notification()
        try:
            await BaseService.text_broadcast(
                [Answer(chat_tg_id=tg_id, text=text, reply_markup=keyboard) for text in texts],
                bot=self.bot,
            )
        except (TelegramBadRequest, TelegramForbiddenError, TelegramNotFound) as error:
            if isinstance(error, TelegramBadRequest) and not any(
                reason in error.message.casefold()
                for reason in (
                    'chat not found', 'user not found', 'user is deactivated', 'user_bot_to_bot_disabled',
                )
            ):
                raise
            botlog.logger.warning(
                'Telegram-уведомление пропущено: получатель недоступен',
                key=key,
                chat_id=tg_id,
                reason=error.message,
            )
        for event_key, event_payload in entries:
            await self.store.delete_if_unchanged(event_key, event_payload)

    async def send_batch(self, entries: list[tuple[str, dict[str, str]]]) -> None:
        header = MessageText.BATCH_HEADER
        text = header
        pending = []
        for key, payload in entries:
            try:
                texts = self.notification_texts(key, self.notification_kind(key), payload)
            except (KeyError, ValueError):
                botlog.logger.exception('Не удалось подготовить Telegram-уведомление', key=key)
                continue
            if not texts:
                continue
            if len(texts) != 1 or len(texts[0]) + len(header) + 2 > 4096:
                if pending:
                    await self.deliver([text], pending)
                    text, pending = header, []
                await self.deliver(texts, [(key, payload)])
                continue
            if len(text) + len(texts[0]) + 2 > 4096:
                await self.deliver([text], pending)
                text, pending = header, []
            text += '\n\n' + texts[0]
            pending.append((key, payload))
        if pending:
            await self.deliver([text], pending)

    async def send_pending(self) -> None:
        if monotonic() < self.retry_at:
            return

        batches = {}
        now = int(time())
        async for key, payload in self.store.pending():
            try:
                due = payload.get('batch_due_at')
                if due:
                    if int(due) <= now:
                        batches.setdefault(payload['tg_id'], {})[key] = payload
                    continue
                kind = self.notification_kind(key)
                if kind == self.store.hashs.ACCOUNT_LINK:
                    await self.send_account_link(key, payload)
                else:
                    await self.send_notification(key, kind, payload)
            except TelegramRetryAfter as error:
                self.retry_at = monotonic() + error.retry_after
                botlog.logger.warning(
                    'Telegram ограничил отправку уведомлений',
                    key=key,
                    retry_after=error.retry_after,
                )
                return
            except (TelegramNetworkError, TelegramServerError) as error:
                botlog.logger.warning(
                    'Временная ошибка доставки Telegram-уведомления',
                    key=key,
                    reason=error.message,
                )
            except Exception:
                botlog.logger.exception('Не удалось отправить Telegram-уведомление', key=key)

        for tg_id, entries in batches.items():
            lock = self.store.lock_batch(tg_id)
            try:
                if not await lock.acquire(blocking=False):
                    continue
                try:
                    pending = await self.store.current_batch(entries)
                    await self.send_batch(pending)
                finally:
                    await lock.release()
            except TelegramRetryAfter as error:
                self.retry_at = monotonic() + error.retry_after
                return
            except LockError:
                continue
            except Exception:
                botlog.logger.exception('Не удалось отправить пакет Telegram-уведомлений', chat_id=tg_id)


message_sender = MessageSender()
