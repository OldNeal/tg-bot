from app.exception.args import UserSearchIdError, UserSearchValueError


USER_SEARCH_FIELDS = {
    'user_id': '🏷 Внутренний ID',
    'tg_id': '🆔 Telegram ID',
    'ds_id': '🆔 Discord ID',
    'name': '🪦 Имя',
    'username': '🔗 Username',
}


def parse_user_search(field: str, text: str | None) -> dict[str, int | str]:
    value = (text or '').strip()
    if not value:
        raise UserSearchValueError()
    if field in ('user_id', 'tg_id', 'ds_id'):
        try:
            parsed_value = int(value)
        except ValueError:
            raise UserSearchIdError() from None
        if parsed_value <= 0:
            raise UserSearchIdError()
        return {field: parsed_value}
    if field == 'username':
        value = value.lstrip('@').strip()
        if not value:
            raise UserSearchValueError()
    return {field: value}
