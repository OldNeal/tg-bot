from telegram_click_aio.argument import Argument


history_arguments = [
    Argument(name=['user'], description='Внутренний ID игрока', type=str, example='123', optional=True),
    Argument(name=['date'], description='Дата и время с часовым поясом', type=str,
             example='2024-01-31T12:00:00+03:00', optional=True),
    Argument(name=['old'], description='Прежний путь и последовательность или - для смертного',
             type=str, example='1:9', optional=True),
    Argument(name=['new'], description='Новый путь и последовательность или - для смертного',
             type=str, example='1:8', optional=True),
    Argument(name=['note'], description='Примечание или -', type=str, example='Первое зелье', optional=True),
]
