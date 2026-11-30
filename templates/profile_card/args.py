from telegram_click_aio.argument import Argument

caption = Argument(
    name=['caption', 'c'],
    description='Подпись к карточке профиля',
    type=str,
    example='Мой профиль',
    optional=True,
)
