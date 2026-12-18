import os, redis.asyncio as redis
from dotenv import load_dotenv
from pathlib import Path
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (BotCommand,
                           BotCommandScopeChat,
                           BotCommandScopeAllPrivateChats,
                           BotCommandScopeAllGroupChats,
                           BotCommandScopeAllChatAdministrators,
                           User)
from aiogram_sentinel import SentinelConfig
from apscheduler.schedulers.asyncio import AsyncIOScheduler

load_dotenv(Path(__file__).parent / '.env')

class Settings:
    core_url = os.getenv('core_url')

    bot_token = os.getenv('bot_token')
    dev_bot_token = os.getenv('dev_bot_token', bot_token)
    _is_dev = os.getenv('is_dev', 'f')

    admins = [int(x) for x in os.getenv('admins').split(',')]
    owner = int(os.getenv('owner'))

    question_moderation_chat_id = int(os.getenv('question_moderation_chat_id'))
    question_create_topic_id = int(os.getenv('question_create_topic_id', '0')) or None
    question_update_topic_id = int(os.getenv('question_update_topic_id', '0')) or None
    question_create_redis_key = os.getenv('question_create_redis_key', 'question_moderation')
    question_update_redis_key = os.getenv('question_update_redis_key', 'question_update_moderation')

    _use_proxy = os.getenv('use_proxy', 'f')
    proxy_url = os.getenv('proxy_url')

    _use_redis = os.getenv('use_redis', 'f')
    redis_url = os.getenv('redis_url')
    state_ttl = int(os.getenv('state_ttl', 60*60*24))
    data_ttl = int(os.getenv('data_ttl', 60*60*24))

    redis_host = os.getenv('redis_host', '127.0.0.1')
    redis_port = int(os.getenv('redis_port', 6379))
    redis_password = os.getenv('redis_password')
    telegram_bridge_source_id = int(os.getenv('telegram_bridge_source_id') or '0')
    telegram_bridge_file_limit = int(os.getenv('telegram_bridge_file_limit') or 10 * 1024 * 1024)
    telegram_group_message_ttl = int(os.getenv('telegram_group_message_ttl', '300'))

    telegram_notifications_enabled = os.getenv('telegram_notifications_enabled', 'true').strip().lower() in {'t', 'true', '1'}
    telegram_notify_activity_points = os.getenv('telegram_notify_activity_points', 'true').strip().lower() in {'t', 'true', '1'}
    telegram_notify_limits = os.getenv('telegram_notify_limits', 'true').strip().lower() in {'t', 'true', '1'}
    telegram_notify_item_give = os.getenv('telegram_notify_item_give', 'true').strip().lower() in {'t', 'true', '1'}
    telegram_notify_item_take = os.getenv('telegram_notify_item_take', 'true').strip().lower() in {'t', 'true', '1'}
    telegram_notify_item_transfer = os.getenv('telegram_notify_item_transfer', 'true').strip().lower() in {'t', 'true', '1'}
    telegram_notify_organ = os.getenv('telegram_notify_organ', 'true').strip().lower() in {'t', 'true', '1'}

    docs_url = os.getenv('docs_url')
    news_url = os.getenv('news_url')
    terms_url = docs_url + os.getenv('terms_url')
    privacy_url = docs_url + os.getenv('privacy_url')

    log_files_path = os.getenv('log_files_path', 'logs/')

    throttling_default_max=int(os.getenv('throttling_default_max', 25))
    throttling_default_per_seconds=int(os.getenv('throttling_default_per_seconds', 60))
    debounce_default_window=int(os.getenv('debounce_default_window', 2))

    info: dict = {}

    @property
    def is_dev(self):
        return True if self._is_dev in ['t', 'true', '1'] else False

    @property
    def token(self):
        return self.dev_bot_token if self.is_dev else self.bot_token

    @property
    def use_redis(self):
        return True if self._use_redis in ['t', 'true', '1'] else False

    @property
    def use_proxy(self):
        return True if self._use_proxy in ['t', 'true', '1'] else False

    @property
    def bot(self) -> User:
        return self.info.get('main')

settings = Settings()

scheduler = AsyncIOScheduler()

if settings.use_proxy:
    bot_session = AiohttpSession(proxy=settings.proxy_url)
else:
    bot_session = AiohttpSession()

if settings.use_redis:
    storage = RedisStorage(
        redis=redis.from_url(settings.redis_url),
        state_ttl=settings.state_ttl,
        data_ttl=settings.data_ttl
    )
else:
    storage = MemoryStorage()

bot = Bot(token=settings.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True), session=bot_session)
dp = Dispatcher(storage=storage)
sentinel_config = SentinelConfig(
    throttling_default_max=settings.throttling_default_max,      # 10 сообщений
    throttling_default_per_seconds=settings.throttling_default_per_seconds, # за 60 секунд
    debounce_default_window=settings.debounce_default_window,      # игнорировать дубли 2 секунды
    backend="redis" if settings.use_redis else 'memory',
    redis_url=settings.redis_url,
)
cmds = {
    'info':'💳 Получить свою карточку',
    'menu':'🧭 Открыть главное меню',

    'beyonder':'🧪 Карточка потустороннего',
    'drink':'🧪 Выпить зелье',
    'upseq':'🔝 Продвинуться',
    'time':'⌛ Узнать дату продвижения',
    'kill':'☠️ Потерять контроль',

    'inventory':'🎒 Посмотреть свой инвентарь',
    'use':'📦 Использовать предмет из инвентаря',
    'transfer':'🎁 Передать предмет другому игроку',
    'achievements':'🏆 Посмотреть свои достижения',

    'organ':'🏛️ Меню организаций',
    'member':'🎎 Карточка участника',
    'titul':'🎖️ Изменить титул участника',
    'exit':'🚪 Покинуть организацию',

    'newspaper':'📰 Меню газет',
    'sub':'🔔 Подписаться на газету',
    'unsub':'🔕 Отписаться от газеты',
    'notify':'📣 Уведомить читателей газеты',

    'wiki':'📚 Меню вики',
    'path':'📜 Информация о путях',
    'ga':'📜 Информация о ВД',

    'question':'❔ Викторина',
    'minigame':'🎮 Камень, ножницы, бумага',
    'chess':'♟ Шахматы',
    'player':'🎮 Карточка игрока',

    'user':'👤 Карточка аккаунта',
    'users':'👥 Список пользователей',
    'chat': '💬 Карточка текущего чата',
    'promo': '🎁 Активировать промокод',

    'items':'📦 Список предметов',
    'shop':'🛒 Магазин',
    'stats':'📊 Получить статистику',
    'help':'📚 Получить справку',
}

private_cmds = {
    'my_pending_questions': '⏳ Мои вопросы на модерации',
    'settings': '⚙️ Открыть настройки аккаунта',
    'link': '🔗 Привязать Discord-аккаунт',
    'promo_list': '🎟 Посмотреть свои промокоды',
}

private_admin_cmds = {
    'promo_create': '🎟 Создать промокод',
    'history_add': '📜 Добавить запись истории',
}

admin_cmds = cmds | private_cmds | private_admin_cmds | {
    'ping':'⌛ Проверить задержку Core и Telegram',
    'downseq':'⬇️ Понизить последовательность',
    'mystate':'🗂️ Ваши куки',
    'mystateclear':'🗑️ Очистить куки',
    'activity_reset':'⛓️‍💥 Сброс лимита очков активности',
}

owner_cmds = admin_cmds | {
    'activity_reset_global':'⛓️‍💥 Сбросить лимит активности всем',
}

async def to_menu_cmds():
    admin_menu = [BotCommand(command=cmd, description=desc) for cmd, desc in admin_cmds.items()]
    owner_menu = [
        BotCommand(command=cmd, description=desc) for cmd, desc in owner_cmds.items()
        if settings.owner in settings.admins or cmd not in private_admin_cmds
    ]
    user_menu = [BotCommand(command=cmd, description=desc) for cmd, desc in cmds.items()]
    private_menu = user_menu + [
        BotCommand(command=cmd, description=desc) for cmd, desc in private_cmds.items()
    ]
    [await bot.set_my_commands(admin_menu, scope=BotCommandScopeChat(chat_id=admin)) for admin in settings.admins]
    await bot.set_my_commands(owner_menu, scope=BotCommandScopeChat(chat_id=settings.owner))
    await bot.set_my_commands(user_menu, scope=BotCommandScopeAllGroupChats())
    await bot.set_my_commands(private_menu, scope=BotCommandScopeAllPrivateChats())
    await bot.set_my_commands(user_menu, scope=BotCommandScopeAllChatAdministrators())
    moderation_menu = [
        BotCommand(command='pending_questions', description='❔ Необработанные вопросы')
    ] + user_menu
    await bot.set_my_commands(
        moderation_menu,
        scope=BotCommandScopeChat(chat_id=settings.question_moderation_chat_id),
    )
