from telegram_click_aio.argument import Argument

from app.tg.args.func import parse_positive_duration


code = Argument(name='code', description='Код промокода', type=str, optional=True, example='WELCOME')


def _limit_argument(name: str, description: str, minimum: int):
    return Argument(
        name=name,
        description=description,
        type=int,
        optional=True,
        example=str(minimum),
        validator=lambda value: minimum <= value <= 2_147_483_647,
    )


total_activation_limit = _limit_argument('total_activation_limit', 'Общий лимит активаций', 1)
user_activation_limit = _limit_argument('user_activation_limit', 'Лимит на игрока', 1)
activation_cooldown = Argument(
    name=['activation_cooldown_seconds', 'cooldown'],
    description='Интервал, например 7d8h6m1s',
    type=int, converter=parse_positive_duration, optional=True, example='7d8h6m1s',
)
