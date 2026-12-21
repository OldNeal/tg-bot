from app.tg.text.base import BaseText


class SettingListText(BaseText):
    showcase_full = '🏆 Витрина заполнена'
    showcase_changed = '🔄 Список изменился. Выберите достижение снова.'
    list_changed = 'Список изменился. Обновите экран.'
    empty_value = 'Значение не может быть пустым.'
    invalid_value = 'Значение отсутствует в списке разрешённых.'

    @staticmethod
    def limit(count, *, minimum=False):
        bound = 'Минимум' if minimum else 'Максимум'
        return f'{bound} значений: {count}'

    @classmethod
    def screen(cls, parameter, *, showcase=False):
        name = cls.html(parameter.name).escape().bold()
        return f"{'🏆 ' if showcase else ''}{name}\n{cls.html(parameter.text_value).escape()}"

    @staticmethod
    def picker(has_options):
        return "🏆 Выберите достижение для витрины." if has_options else "📭 Нет доступных достижений для добавления."

    @classmethod
    def prompt(cls, parameter):
        return f"✒️ Введите значение для «{cls.html(parameter.name).escape()}»"

    @classmethod
    def input_error(cls, error):
        return f"⚠️ {cls.html(error).escape()}"
