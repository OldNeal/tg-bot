from telegram_click_aio.argument import Argument, Selection


grant_arguments = [
    Argument(name='definition', description='Код эффекта', example='effect_code'),
    Selection(name='scope', description='Получатель', allowed_values=[
        'personal', 'organization', 'chat', 'server', 'global',
    ]),
    Argument(name='target_id', description='Внутренний ID получателя, кроме global',
             example='123', type=int, optional=True),
    Argument(name='source', description='Источник эффекта', example='Событие', optional=True, default='Администратор'),
    Argument(name='magnitude', description='Величина эффекта, по умолчанию из каталога', example='1', type=float, optional=True),
    Argument(name='duration_seconds', description='Срок в секундах', example='3600', type=int, optional=True),
    Argument(name='uses', description='Число применений личного эффекта', example='5', type=int, optional=True),
]
grant_id = Argument(name='grant_id', description='ID выдачи', type=int, example='123', validator=lambda value: value > 0)
page = Argument(name='page', description='Номер страницы', type=int, example='1', optional=True, default=1,
                validator=lambda value: value > 0)
