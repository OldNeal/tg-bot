from app.tg.settings import coerce_setting_input, is_setting_available, values_by_tag
from app.validate.core import SettingGroupValidate


def edited_value(groups: list[SettingGroupValidate], tag: str, raw_value: str):
    values = values_by_tag(groups)
    for group in groups:
        for parameter in group.parametrs:
            if parameter.tag != tag or parameter.is_hidden:
                continue
            if is_setting_available(parameter, values):
                return coerce_setting_input(raw_value, parameter)
    raise ValueError('Эта настройка недоступна.')
