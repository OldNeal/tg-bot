# Шаблоны модулей Telegram-бота

В [profile_card](profile_card) находится сквозная заготовка команды `/profile_card`. Она показывает собственную карточку пользователя в личном чате. Подпись можно передать в аргументе команды или ввести после нажатия кнопки. В [patterns](patterns) лежат кодовые заготовки для сценариев, которые нужны отдельным модулям.

## Новый модуль

1. Скопируйте нужные файлы из [profile_card](profile_card) в соответствующие каталоги `app`. Например, `handlers.py` станет `app/tg/handlers/<модуль>.py`, а `errors.py` станет `app/exception/<модуль>.py`. Классы из `fsm.py` добавьте в `app/tg/fsm/state.py` и `app/tg/fsm/utils.py`. Модели разместите в `app/validate`.
2. Замените импорты `templates.profile_card.*` на импорты из `app`. Переименуйте классы, команду, callback-префиксы и префикс FSM. Кнопки, доступные только отправителю, передают его Telegram ID в поле `tg_id`.
3. Подключите роутер в [app/tg/handlers/main.py](../app/tg/handlers/main.py). Если команда нужна в меню Telegram или справке, добавьте её в соответствующий словарь в [config.py](../config.py).
4. В `logic.py` выберите метод Core для новой функции. Чтение и запись данных выполняются в слое логики. Сервис ведёт сценарий и передаёт текст, данные и клавиатуру в `BaseService.answer()`.

## Основные слои

| Слой проекта | Заготовка |
| --- | --- |
| `app/tg/handlers` · роутер, команда, callback, ввод в состоянии | [handlers.py](profile_card/handlers.py) |
| `app/tg/args` · именованный аргумент команды | [args.py](profile_card/args.py) |
| `app/tg/callback` · типизированные данные кнопки и возврат | [callback.py](profile_card/callback.py), [pagination.py](patterns/pagination.py) |
| `app/tg/buttons` · обычная inline-клавиатура и кнопки для rich-сообщения | [buttons.py](profile_card/buttons.py), [rich_keyboard.py](patterns/rich_keyboard.py) |
| `app/tg/fsm` · состояние и префикс данных сценария | [fsm.py](profile_card/fsm.py) |
| `app/tg/text` · HTML-представление с экранированием и случайный текст из файла | [text.py](profile_card/text.py), [file_messages.py](patterns/file_messages.py), [notices.txt](patterns/notices.txt) |
| `app/service` · зависимости сервиса, сценарий, отправка ответа | [service.py](profile_card/service.py) |
| `app/logic` · вызов Core и преобразование результата | [logic.py](profile_card/logic.py) |
| `app/validate` · локальная модель данных и расширение модели Core | [models.py](profile_card/models.py), [core_model.py](patterns/core_model.py) |
| `app/exception` · ошибка с параметром в тексте | [errors.py](profile_card/errors.py) |

## Дополнительные сценарии

| Сценарий | Заготовка и подключение |
| --- | --- |
| Поиск с пагинацией | [pagination.py](patterns/pagination.py). Передавайте номер страницы с нуля и общее число страниц. Фильтр поиска можно хранить в FSM, а из callback передавать номер страницы. См. [StatsService](../app/service/stats.py) и [WikiService](../app/service/wiki.py). |
| Подтверждение действия | [confirmation.py](patterns/confirmation.py). Значение `confirmed` определяет действие или отмену. Перед изменением записи по `record_id` заново проверьте права пользователя и актуальность операции. |
| Deep link | [deep_link.py](patterns/deep_link.py). Подключите `CommandStart(deep_link=True)` и `FeatureDeep.filter()` к одному обработчику. Перед чтением записи проверьте доступ пользователя к `record_id`. |
| Redis и ключи с TTL | [redis_store.py](patterns/redis_store.py). Добавьте экземпляр хранилища в [Store](../app/redis/store.py). Ключи и операции находятся в отдельных классах, как в `UserHashs` и `UserStore`. |
| Middleware и внедрение сервиса | [middleware.py](patterns/middleware.py) показывает измерение времени. [handlers.py](profile_card/handlers.py) показывает подключение `ServiceMiddleware` для сообщений и callback. |
| Настройки с типами и зависимостями | [settings_editor.py](patterns/settings_editor.py). Перед сохранением значения проверьте доступ пользователя к редактированию выбранной сущности. |
| Фоновая обработка | [scheduled_job.py](patterns/scheduled_job.py). Передайте проектный планировщик и асинхронный обработчик. Зарегистрируйте задачу при запуске по примеру [MessageSender](../app/service/message.py). |
| Структурированное логирование | [logging.py](patterns/logging.py). Используйте общий `botlog`. Для отдельной категории файлов см. [LogPaths](../app/logging/paths.py) и [BotLog](../app/logging/base.py). |
| Новый метод Core | Добавьте операцию в контракт Core и обновите клиент по [app/core/MANIFEST.md](../app/core/MANIFEST.md). Затем вызовите метод из класса логики по образцу [logic.py](profile_card/logic.py). |
| Асинхронная проверка сервиса | [service_checks.py](patterns/service_checks.py). Подменяет логику, FSM и отправку, поэтому не обращается к Telegram, Core или Redis. |

## Как выбрать образец по модулю

| Модуль проекта | Что взять за основу |
| --- | --- |
| [main](../app/service/main.py) | Меню, карточка, поиск, настройки пользователя |
| [help](../app/service/help.py) | Экран справки и переходы через inline-кнопки |
| [activity](../app/service/activity.py) | Короткая команда с вызовом Core, вывод лимитов и отдельный [обработчик активности](../app/logic/tracker.py) |
| [beyonder](../app/service/beyonder.py) | Операции с подтверждением и случайные фразы из текстовых файлов |
| [items](../app/service/items.py) | Список, выбор сущности, проверка количества и пошаговый ввод |
| [news_paper](../app/service/news_paper.py) | Поиск, подписка, редактирование настроек и рассылка |
| [organ](../app/service/organ.py) | Карточка сущности, участники, роли и группы настроек |
| [promocode](../app/service/promocode.py) | Deep link, пошаговый ввод, подтверждение и административные действия |
| [question](../app/service/question.py) | Несколько состояний FSM, проверка введённых данных, модерация и таймер |
| [stats](../app/service/stats.py) | Сводка, поиск, переключение страниц |
| [wiki](../app/service/wiki.py) | Каталог, карточка и возврат из списка к результатам поиска |
| [message](../app/service/message.py) | Планировщик, чтение ожидающих записей из Redis, форматирование уведомлений |

Проверка сквозного примера из корня проекта:

```powershell
python -m unittest -v templates.patterns.service_checks
```
