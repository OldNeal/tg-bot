from app.core.schemas import SettingGroupMetadata, SettingParametrMetadata, SettingTypeMetadata
from config import cmds, private_admin_cmds, private_cmds
from app.tg.text.base import BaseText
from app.validate.core import AnswerBeyonderSistemInfo
from app.tg.text.emodzi import Emodzi


class HelpText(BaseText):
    @classmethod
    def llm_prompt(cls):
        return '🤖 Напишите вопрос о командах бота. Я передам его ИИ вместе со справкой.'

    @classmethod
    def llm_waiting(cls):
        return '🤔 Старый Нил думает…'

    @classmethod
    def llm_invalid_question(cls):
        return '❌ Введите вопрос длиной от 1 до 2000 символов.'

    @classmethod
    def llm_unavailable(cls):
        return '⚠️ Не удалось получить ответ Старого Нила. Попробуйте отправить вопрос ещё раз.'

    @classmethod
    def llm_response(cls, content: str):
        text = content[:3500]
        if len(content) > 3500:
            text += '…'
        return (cls.html('🤖 Ответ Старого Нила')
                + cls.html(text).escape().blockquote(True))

    @classmethod
    def cmds(self, private: bool = False, admin: bool = False):
        commands = cmds
        if private:
            commands = commands | private_cmds
            if admin:
                commands = commands | private_admin_cmds
        separator = self.html.separator(n=2)
        return '📜 Все команды' + separator + self.html.joined(
            [f'/{command} - {description}' for command, description in commands.items()],
            sep=separator,
        )

    @classmethod
    def main(self):
        return '📚 Меню справки'

    @classmethod
    def settings_help(
        cls,
        type_info: SettingTypeMetadata | None,
        group: SettingGroupMetadata | None,
        parameters: list[SettingParametrMetadata],
    ) -> str:
        sections = ['⚙️ Параметры настроек']
        if type_info:
            title = cls.html(f'{type_info.emodzi} {type_info.name}').escape().bold()
            sections.append(f'{title}\n{cls.html(type_info.description).escape()}')
        if group:
            title = cls.html(f'{group.emodzi or "⚙️"} {group.name}').escape().bold()
            sections.append(f'{title}\n{cls.html(group.description).escape()}' if group.description else title)
        sections.extend(cls.setting_parameter(parameter) for parameter in parameters)
        if not parameters:
            sections.append('Нет параметров для отображения.')
        return '\n\n'.join(sections)

    @classmethod
    def setting_parameter(cls, parameter: SettingParametrMetadata) -> str:
        title = ' '.join(filter(None, (parameter.emodzi, parameter.name)))
        tag = cls.html(parameter.tag).escape().code()
        lines = [f'{cls.html(title).escape().bold()} ({tag})']
        if parameter.description:
            lines.append(cls.html(parameter.description).escape())
        if not parameter.is_redact:
            lines.append('Только для просмотра.')
        choices = parameter.choises or {}
        values = parameter.allowed_values or choices
        if values:
            options = []
            for value in values:
                code = cls.html(str(value)).escape().code()
                label = choices.get(str(value))
                options.append(f'{code} ({cls.html(str(label)).escape()})' if label else code)
            lines.append('Допустимые значения — ' + ', '.join(options))
        constraints = (
            ('Тип значения', parameter.value_type),
            ('Минимум', parameter.min_value),
            ('Максимум', parameter.max_value),
            ('Минимальная длина', parameter.min_length),
            ('Максимальная длина', parameter.max_length),
            ('Минимальный ключ', parameter.key_min_value),
            ('Максимальный ключ', parameter.key_max_value),
            ('Шаблон', parameter.pattern),
        )
        lines.extend(
            f'{label} — {cls.html(str(value)).escape().code()}'
            for label, value in constraints if value is not None
        )
        for dependency in parameter.depends_on or []:
            condition = dependency.description or f'{dependency.tag} {dependency.operator} {dependency.value}'
            lines.append(f'Условие — {cls.html(condition).escape()}')
        for subparameter in parameter.subparameters or []:
            if not subparameter.is_hidden:
                label = cls.html(subparameter.name).escape()
                description = f' — {cls.html(subparameter.description).escape()}' if subparameter.description else ''
                lines.append(f'• {label}{description}')
        return '\n'.join(lines)

    @classmethod
    def beyonder_sistem(self, data: AnswerBeyonderSistemInfo):
        return '⚗️ Система потусторонних' + self.html.separator(n=2) + self.html.joined([
            '🔼 В боте, чтобы перейти на следущюю последовательность нужно переваривать зелья опрделенное количество времени.',
            '⌛ Время можно ускорить, изучая метод действия',
            f'🧪 Таблица (посл. - дней - {Emodzi.activity_point_emodzi()} для 100% метода действия)'
        ], self.html.separator(n=2)) + self.html.joined([
            f'{seq.number} - {seq.days} дн. - {seq.rsp} {Emodzi.activity_point_emodzi()}' for seq in sorted(data.sequences, key=lambda x: x.number)
            ]).blockquote() + self.html.separator(n=2) + f'❗ Важно, тут указаны дни и {Emodzi.activity_point_emodzi()} для зелья 0 посл., но точное кол-во дней и {Emodzi.activity_point_emodzi()} зависит от кол-ва путей под ВД. Если путь один, то 30 дней, если путей 2, то 60 дней и т.д.'

    @classmethod
    def madness(cls):
        return '🌀 Безумие накапливается каждый день. Рост, успокоение и порог зависят от последовательности; текущие значения видны в собственной карточке потустороннего.\n\n⚠️ При 80% порога появляется предупреждение. При достижении порога состояние становится критическим: каждые три дня проходит проверка, и без защиты игрок теряет контроль и понижается на последовательность. Потеря контроля на 9-й последовательности делает игрока смертным.\n\n🛡 После продвижения действует защита на 24 часа. При смене пути дополнительно начисляются очки безумия и увеличивается ежедневный рост; размер штрафа зависит от близости путей. При потере контроля после смены пути возможно возвращение к прежнему пути и последовательности.\n\n🧘 Снизить безумие можно медитацией в своей карточке, потратив очки активности. Стоимость и доступное количество показываются перед подтверждением. Уведомления о безумии можно настроить в личных настройках.'
