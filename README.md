# OldNeal TG

Telegram-бот проекта «Старый Нил» на Python и aiogram. Бот принимает команды и нажатия кнопок, выполняет игровые операции через API OldNeal Core и отправляет уведомления. Redis хранит данные бота, в том числе очередь уведомлений и вопросы на модерации.

| Команда | Назначение |
| --- | --- |
| `/menu`, `/help` | Главное меню и справка |
| `/info`, `/settings` | Карточка игрока и настройки аккаунта. Настройки открываются в личном чате |
| `/beyonder`, `/inventory`, `/transfer` | Карточка потустороннего, инвентарь и передача предметов |
| `/organ`, `/newspaper` | Организации, газеты и подписки |
| `/wiki`, `/question`, `/stats` | Игровая вики, викторина и статистика |
| `/promo` | Активация промокода |

## Локальный запуск

Понадобятся Python 3.13, запущенные OldNeal Core и Redis, токен Telegram-бота и чат модерации, в который бот может отправлять сообщения. Числовой ID чата и ID темы можно посмотреть командой `/chat_id` в работающем экземпляре бота.

Установите зависимости из корня репозитория. Команды ниже предназначены для PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Создайте файл `.env` рядом с [config.py](config.py) и подставьте свои значения. В `admins` перечислите числовые Telegram ID через запятую, в `owner` укажите ID владельца. Администраторы и владелец должны открыть личный чат с ботом, чтобы он смог зарегистрировать для них меню команд.

```dotenv
bot_token=YOUR_TELEGRAM_BOT_TOKEN
admins=123456789,987654321
owner=123456789
question_moderation_chat_id=-1001234567890

core_url=http://127.0.0.1:8000
redis_host=127.0.0.1
redis_port=6379

docs_url=https://docs.example.com/
news_url=https://t.me/example_channel
terms_url=terms/
privacy_url=privacy/
```

Укажите `docs_url` с завершающим слешем. Бот добавляет к нему относительные пути `terms_url` и `privacy_url`. Храните токен и пароль Redis в локальном файле окружения.

| Дополнительные переменные | Назначение |
| --- | --- |
| `redis_password` | Пароль, если Redis требует аутентификацию |
| `use_redis=true`, `redis_url` | Хранение состояний диалога (FSM) и данных aiogram-sentinel в Redis. По умолчанию они хранятся в памяти. Подключение к Redis через `redis_host` и `redis_port` используется в обоих режимах |
| `state_ttl`, `data_ttl` | Срок хранения состояния и данных FSM в Redis в секундах. По умолчанию 86400 для каждого |
| `question_create_topic_id`, `question_update_topic_id` | ID тем для модерации новых вопросов и правок. Значение `0` означает отправку без указания темы |
| `is_dev=true`, `dev_bot_token` | Запуск с токеном бота для разработки. При отсутствии `dev_bot_token` используется `bot_token` |
| `use_proxy=true`, `proxy_url` | Прокси для подключения к Telegram |
| `telegram_notifications_enabled` | Включение фоновой отправки уведомлений. По умолчанию `true` |
| `telegram_group_message_ttl` | Общий срок автоудаления сообщений бота в секундах, по умолчанию 300. В настройках группы срок задаётся в минутах. Значение `null` использует общий срок, `0` выключает автоудаление. Нажатие кнопки или ответ на сообщение запускает его таймер заново. Очистка запускается раз в минуту. Заявки на модерацию вопросов исключены из автоудаления |
| `log_files_path` | Каталог файловых логов. По умолчанию `logs/` |

Запустите бота и отправьте ему `/menu` в Telegram.

```powershell
.\.venv\Scripts\python.exe run.py
```

[run.py](run.py) проверяет Telegram, Core и Redis, регистрирует команды и запускает получение обновлений через long polling. При старте бот удаляет webhook и сбрасывает накопившиеся обновления.

## Docker

[Dockerfile](Dockerfile) собирает образ на Python 3.13. Перед сборкой исключите из контекста локальные `.env*` и `logs/` через `.dockerignore`. Для [entrypoint.sh](entrypoint.sh) используйте окончания строк LF.

```powershell
docker build -t oldneal-tg .
docker run --rm --name oldneal-tg --env-file .env.docker -e log_files_path=/home/botuser/logs oldneal-tg
```

Заполните `.env.docker` по тому же образцу и задайте адреса Core и Redis, доступные из контейнера. Если сервисы запущены на компьютере с Docker Desktop, используйте `host.docker.internal`. Для сервисов в общей сети Docker укажите их сетевые имена и передайте имя сети через `--network`.

## Структура проекта

| Путь | Назначение |
| --- | --- |
| [app/tg/](app/tg/) | Роутеры, обработчики, кнопки, тексты, аргументы команд и состояния FSM |
| [app/service/](app/service/) | Сценарии взаимодействия с пользователем и отправка сообщений |
| [app/logic/](app/logic/) | Вызовы Core и обработка результатов |
| [app/core/](app/core/) | Сгенерированный клиент Core. Команда обновления описана в [манифесте](app/core/MANIFEST.md) |
| [app/redis/](app/redis/) | Хранилища и подключение к Redis |
| [templates/](templates/README.md) | Шаблоны модулей и отдельных компонентов с примерами подключения |

Проверка сценариев из шаблона карточки пользователя с подменой внешних вызовов:

```powershell
.\.venv\Scripts\python.exe -m unittest -v templates.patterns.service_checks
```
