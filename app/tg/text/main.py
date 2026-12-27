from app.tg.text.base import Templates, BaseText
from app.validate.core import AnswerProfileInfo, AnswerUserBody
from app.tg.settings import is_setting_available, selected_setting_group, values_by_tag, setting_value_text

class MainText(BaseText):
    def __init__(self, data: AnswerProfileInfo):
        self.data: AnswerProfileInfo = data

    @classmethod
    def start(cls):
        return (
            '👋 Добро пожаловать в «Старый Нил»!\n\n'
            'Чтобы стать потусторонним, выберите путь и выпейте зелье. '
            'Можно начать и с вопроса викторины.'
        )

    @classmethod
    def menu(self):
        return '🧭 Главное меню'

    @classmethod
    def user_settings_editor(cls, groups, group_tag: str | None = None):
        choice_labels = {
            'notify_platform': {'auto': 'Все подключённые платформы', 'telegram': 'Telegram', 'discord': 'Discord', 'both': 'Telegram и Discord'},
            'notify_type': {
                'ephemeral_message': 'Сообщение только для вас',
                'private_chat': 'В личный чат с ботом',
            },
        }
        lines = []
        values = values_by_tag(groups)
        selected = selected_setting_group(groups, group_tag)
        for group in [selected] if selected else []:
            for parameter in group.parametrs:
                if parameter.is_hidden or not is_setting_available(parameter, values):
                    continue
                value = setting_value_text(parameter, choice_labels.get(parameter.tag))

                emoji = parameter.emodzi or group.emodzi or '⚙️'
                custom_emoji_id = parameter.custom_emodzi_id or group.custom_emodzi_id
                icon = cls.html(emoji).emoji(custom_emoji_id)
                line = f'{icon} {cls.html(parameter.name).escape()}: {cls.html(str(value)).escape()}'
                lines.append(line)

        group_name = f' ({selected.name})' if selected else ''
        title = cls.html(f'⚙️ Настройки аккаунта{group_name}').escape().bold()
        return title + cls.html.joined(lines).blockquote()

    @property
    def info(self):
        member_text = ['🏛 В организации не состоит']
        beyonder_text = ['🔮 Обычный смертный']

        member = self.data.member
        beyonder = self.data.beyonder
        user = self.data.purpose or self.data.user
        telegram = user.telegram

        if member:
            member_text = [f'🏛 Организация: {member.organ_name}',
            f'⚜️ Ранг: {member.rank_name} ({member.rank})']
            if member.titul:
                member_text.append(f'🎖 Титул: {self.html(member.titul).escape()}')

        if beyonder:
            if beyonder.seq > 0:
                beyonder_text = [f'🔮 Путь: {beyonder.path_name}',
                f'🧪 Последовательноcть: {beyonder.seq} - {beyonder.seq_name}']
            elif beyonder.seq == 0:
                beyonder_text = [f'🎗 {beyonder.seq_name}']
            elif beyonder.seq < 0:
                beyonder_text = [f'🏵 {beyonder.seq_name}']

        user_id = telegram.tg_id if telegram else user.user_id
        username = telegram.username if telegram else None
        return f'{self.html(user.emodzi or '🪪').custom_emoji(user.custom_emodzi_id) if user.custom_emodzi_id else user.emodzi or '🪪'} ' + self.user_mention(user) + self.html(self.html.joined([
                f'🏷 ID: {user_id} ({user.user_id})',
                f'🔗 Имя пользователя: {self.html(username or '❌').escape().openmessage(telegram.tg_id) if telegram else '❌'}',
            ] + member_text + beyonder_text)).blockquote()

    def info_with_achievements(self):
        achievements = self.data.achievements
        if not achievements:
            return self.info
        title = self.html('🏆 Достижения').bold()
        lines = []
        for achievement in achievements:
            custom_id = achievement.custom_emodzi_id
            emoji = self.html(achievement.emodzi or '🏅').escape().emoji(
                self.html(custom_id).escape() if custom_id else None,
            )
            lines.append(f'{emoji} {self.html(achievement.name).escape()}')
        return f'{self.info}\n\n{title}' + self.html.joined(lines).blockquote()

    @classmethod
    def check_ping(self, core_ping: int | None = None, tg_ping: int | None = None,
                   postgres_ping: int | None = None, redis_ping: int | None = None):
        core = f'{core_ping} мс' if core_ping is not None else 'недоступен'
        telegram = f'{tg_ping} мс' if tg_ping is not None else 'недоступен'
        postgres = f'{postgres_ping} мс' if postgres_ping is not None else 'недоступен'
        redis = f'{redis_ping} мс' if redis_ping is not None else 'недоступен'
        title = self.html('📡 Состояние соединения').bold()
        return title + self.html.joined([
            f'🖥 Задержка сервера: {core}',
            f'✈️ Telegram API: {telegram}',
            f'🐘 PostgreSQL: {postgres}',
            f'🔴 Redis: {redis}',
        ]).blockquote()

    @classmethod
    def state_clear(self):
        return '✅ Куки очищены'

    @classmethod
    def state_pop(self):
        return '✅ Кук удален'

    @classmethod
    def state_dont_pop(self):
        return '❌ Кук не найден'

    @classmethod
    def users_list(cls, count: int, page: int, max_page: int):
        if not count:
            return '❌ Пользователей нет'
        return f'👥 Пользователи: {count} {cls.page_text(page, max_page)}'

    @classmethod
    def users_search_fields(cls):
        return '🔎 Выберите критерий поиска'

    @classmethod
    def users_search_input(cls, field: str):
        labels = {
            'user_id': 'внутренний ID',
            'tg_id': 'Telegram ID',
            'ds_id': 'Discord ID',
            'username': 'username или его часть',
            'name': 'имя или его часть',
        }
        prompt = f'✒️ Введите {labels[field]}'
        if field in ('username', 'name'):
            prompt += '\nПоиск по профилям Telegram и Discord.'
        return prompt

    @classmethod
    def users_search_results(cls, count: int, page: int, max_page: int):
        if not count:
            return '❌ Пользователи по этому запросу не найдены'
        return f'🔎 Найдено пользователей: {count} {cls.page_text(page, max_page)}'

    @classmethod
    def user_info(cls, user: AnswerUserBody, *, show_discord: bool = False):
        telegram = user.telegram
        discord = user.discord
        details = [f'🏷 Внутренний ID: {user.user_id}']
        if show_discord and discord is not None:
            if discord.global_name:
                details.append(f'🪦 Имя: {cls.html(discord.global_name).escape()}')
            details.extend([
                f'🆔 Discord ID: {discord.ds_id}',
                f'🔗 Username: {cls.html(discord.username).escape()}',
            ])
        else:
            details.extend([
                f'🪦 Имя: {cls.user_mention(user)}',
                f'🆔 Telegram ID: {telegram.tg_id if telegram else "❌"}',
                f'🔗 Username: {cls.html(telegram.username or '❌').escape().openmessage(telegram.tg_id) if telegram else '❌'}',
            ])
        return '👤 Аккаунт' + cls.html(cls.html.joined(details)).blockquote()

    @classmethod
    def discord_unlink_confirm(cls, user: AnswerUserBody):
        return cls.user_info(user, show_discord=True) + '\n\n🔓 Вы хотите отвязать этот Discord-аккаунт?'

    @classmethod
    def user_updated(cls):
        return '✅ Информация о пользователе обновлена'

    @classmethod
    def user_deleted(cls, user: AnswerUserBody):
        return f'✅ {cls.html('Ваш').escape().openmessage(user.telegram.tg_id)} аккаунт удалён. Если вы продолжите использовать бота, то он создаст вам новый аккаунт.'

    @classmethod
    def user_delete_cancelled(cls):
        return '🗑 Удаление аккаунта отменено'

    @classmethod
    def user_delete_confirm(cls, user: AnswerUserBody):
        return f'🗑 {cls.html('Вы').escape().openmessage(user.telegram.tg_id)} хотите удалить свой аккаунт? Все данные и игровой прогресс будут удалены. Восстановить их будет нельзя'

    @classmethod
    def get_activity_points(self, activity_points: int):
        return f'🪙 Получены очки активности: {activity_points}'
