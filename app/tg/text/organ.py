import json
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

from app.core.schemas import (
    AnswerOrganChronicle,
    AnswerOrganQuest,
    AnswerOrganQuestRanking,
    AnswerUserBody,
    OrganEvent,
)
from app.tg.text.base import BaseText
from app.validate.core import AnswerOrganInfo, AnswerMemberInfo, AnswerOrganInfoDescription, SettingGroupValidate, AnswerOrganInfoMembers, AnswerOrganGive
from app.tg.settings import is_setting_available, selected_setting_group, values_by_tag, setting_value_text

class OrganText(BaseText):
    def __init__(self, data: AnswerOrganInfo | AnswerOrganInfoDescription | AnswerOrganInfoMembers):
        self.data = data

    @classmethod
    def quest(cls, data: AnswerOrganQuest) -> str:
        quest = data.quest
        target = quest.target * quest.participants if quest.kind == 'team' else quest.target
        item = escape(data.reward_item.name)
        warehouse = f'№{data.warehouse_id}' if data.warehouse_id else 'будет создан при получении награды'
        lines = [
            f'📜 Задание: {escape(quest.name)}',
            f'⏳ До {quest.week_end:%d.%m.%Y} 00:00 МСК',
            f'📊 Прогресс: {data.progress} / {target}',
            f'✅ Выполнено за неделю: {data.completions}',
            f'🏅 Получено: {data.points} {item}',
            f'🎁 Награда за выполнение: {quest.reward} {item}',
            f'📦 Склад: {warehouse}',
        ]
        return cls.html('🎯 Квест недели').bold() + cls.html.joined(lines).blockquote()

    @classmethod
    def quest_ranking(cls, data: AnswerOrganQuestRanking | None) -> str:
        title = cls.html('🏆 Рейтинг организаций').bold()
        if data is None:
            return f'{title}\n\nЗа эту неделю квеста нет.'
        period = f'📅 С {data.quest.week_start:%d.%m.%Y} до {data.quest.week_end:%d.%m.%Y} 00:00 МСК'
        details = f'🎯 {escape(data.quest.name)}\n{period}'
        if not data.results:
            return f'{title}\n\n{details}\n\n📭 Результатов пока нет'
        lines = [
            f'{index}. <b>{escape(row.organ_name)}</b> — {row.points} 🏅 · ✅ {row.completions}'
            for index, row in enumerate(data.results[:10], 1)
        ]
        return f'{title}\n\n{details}\n\n{cls.html.joined(lines).blockquote(expandable=True)}'

    @classmethod
    def chronicle(cls, data: AnswerOrganChronicle, event_type: str | None) -> str:
        title = cls.html('📜 Летопись').bold()
        if data.page.max > 1:
            title += f' {cls.page_text(data.page.number, data.page.max)}'
        if event_type:
            title += f'\n{EVENTS[event_type]}'
        if not data.events:
            return cls.html.joined([title, 'Записей пока нет.'])

        entries = [chronicle_entry(event) for event in data.events]
        return cls.html.joined([title, *entries], sep='\n\n')

    @property
    def user_name(self):
        return self.user_mention(self.data.user)

    @property
    def organ_name(self):
        return self.html(self.data.organ.name).escape()
 

    @classmethod
    def menu(self):
        return '🏛️ Меню'

    @classmethod
    def search(self, value: str, count: int, page: int, max_page: int):
        if count == 0:
            return f'❌ По запросу «{self.html(value).escape()}» ничего не найдено'
        return (
            f'🔎 По запросу «{self.html(value).escape()}» найдено организаций: {count} '
            f'{self.page_text(page, max_page)}'
        )

    @classmethod
    def application_choices(cls, count: int, page: int, max_page: int):
        if not count:
            return '📭 Сейчас нет организаций, принимающих заявки'
        return f'📝 Выберите организацию для подачи заявки {cls.page_text(page, max_page)}'

    @classmethod
    def to_search(self):
        return '✒️ Введите поисковой запрос'

    def members(self, page: int, max_page: int):
        return f'👥 Все участники {self.page_text(page, max_page)}' if max_page > 0 else '❌ Участников нету'
    
    @classmethod
    def list(self, page: int, max_page: int):
        return f'📜 Все организации {self.page_text(page, max_page)}'

    @property
    def info(self):
        organ = self.data.organ
        return f'{self.html(organ.emodzi or '🏛').escape().emoji(organ.custom_emodzi_id)} {self.html(organ.name).escape()}' + self.html(self.html.joined([
            f'🏷 ID: {organ.id}',            
            f'👑 Глава: {self.user_mention(organ.owner.user) if organ.owner else "❌"}',
            f'👥 Участников: {organ.member_counts}',
        ])).blockquote()

    @property
    def desc(self):
        return (self.html('🪶 Описание').separator(n=2) + self.html(self.data.description).escape()) if self.data.description else '🪶 Описание отсутствует'

    @classmethod
    def member(self, user: AnswerMemberInfo):
        member = [f'🏛 В организации не состоит']

        if user.member:
            member = [f'🏛 Организация: {self.html(user.member.organ_name).escape()}',
            f'⚜️ Ранг: {self.html(user.member.rank_name).escape()} ({user.member.rank})']
            if user.member.titul:
                member.append(f'🎖 Титул: {self.html(user.member.titul).escape()}')
            #f'⌛ Состоит в организации дней: {(datetime.now() - datetime.fromisoformat(user.member.login_at)).days}'

        telegram = user.purpose.telegram
        user_id = telegram.tg_id if telegram else user.purpose.user_id
        username = telegram.username if telegram else None
        return '🎎 ' + self.user_mention(user.purpose) + self.html(self.html.joined([
            f'🏷 ID: {user_id} ({user.purpose.user_id})',
            f'🔗 Имя пользователя: {self.html(username or '❌').escape().openmessage(telegram.tg_id) if telegram else '❌'}'
            ] + member)).blockquote()
    
    @classmethod
    def top(self):
        return '🏆 Топ организаций по количеству участников'





    @property
    def login(self):
        return '🎎 ' + self.user_name + f' стал участником организации {self.organ_name}'

    @classmethod
    def to_exit(self):
        return '🚪 Вы хотите выйти из организации?'

    @property
    def exit(self):
        return '🚪 ' + self.user_name + f' вышел из организации "{self.organ_name}"'
    
    @property
    def cancel_exit(self):
        return '🚪 ' + self.user_name + f' передумал выходить из организации "{self.organ_name}"'

    @property
    def create(self):
        return '➕ ' + self.user_name + f' создал организацию "{self.organ_name}"'

    @classmethod
    def parametr_value(self, value):
        if isinstance(value, bool): 
            return '✅' if value else '❌'
        return value

    @classmethod
    def to_enter_paramet(self):
        return '✒️ Отправьте новые настройки'

    @classmethod
    def settings(self, setting: SettingGroupValidate):
        return '⚙️ Настройки' + self.html.joined([
            f'{self.html(p.emodzi or '').emoji(p.custom_emodzi_id)} {p.name}: {self.parametr_value(p.value)}' for p in setting.parametrs if not p.is_hidden
        ]).blockquote()

    @classmethod
    def settings_values(self, values: dict):
        return '⚙️ Настройки' + self.html.json_format(values, indent=4).escape().code().pre('json')   

    @classmethod
    def settings_editor(self, groups, group_tag: str | None = None):
        lines = []
        values = values_by_tag(groups)
        selected = selected_setting_group(groups, group_tag)
        for group in [selected] if selected else []:
            for parameter in group.parametrs:
                if parameter.is_hidden or not is_setting_available(parameter, values):
                    continue
                if parameter.subparameters:
                    emoji = parameter.emodzi or group.emodzi or '⚙️'
                    icon = self.html(emoji).emoji(parameter.custom_emodzi_id or group.custom_emodzi_id)
                    lines.append(f'{icon} {self.html(parameter.name).escape()}: открыть вложенные настройки')
                    continue
                value = setting_value_text(parameter)
                emoji = parameter.emodzi or group.emodzi or '⚙️'
                icon = self.html(emoji).emoji(parameter.custom_emodzi_id or group.custom_emodzi_id)
                lines.append(
                    f'{icon} {self.html(parameter.name).escape()}: {self.html(str(value)).escape()}'
                )
        group_name = f' ({selected.name})' if selected else ''
        heading = self.html(f'⚙️ Настройки организации{group_name}').escape().bold()
        return heading + self.html.joined(lines).blockquote() if lines else heading

    @classmethod
    def settings_subparameters(self, parameter):
        lines = []
        for subparameter in parameter.subparameters or []:
            if subparameter.is_hidden:
                continue
            value = (parameter.value or {}).get(subparameter.tag, subparameter.default_value)
            if isinstance(value, bool):
                value = '✅ Да' if value else '❌ Нет'
            icon = self.html(subparameter.emodzi or '⚙️').emoji(subparameter.custom_emodzi_id)
            lines.append(
                f'{icon} {self.html(subparameter.name).escape()}: {self.html(str(value)).escape()}'
            )
        title = self.html(parameter.name).escape().bold()
        return title + self.html.joined(lines).blockquote()
    
    @property
    def capture(self):
        return '👑 ' + self.user_name + f' захватил организацию "{self.organ_name}"'

    @classmethod
    def to_create(self):
        return '✒️ Отправьте имя новой организации'

    @classmethod
    def my_organ(self):
        return '❌ Вы не состоите в организации.'


    def uprank(self, rank: int):
        return '🔼 ' + self.user_mention(self.data.purpose) + f' был повышен до {rank} ранга'
    
    def downrank(self, rank: int):
        return '🔽 ' + self.user_mention(self.data.purpose) + f' был понижен до {rank} ранга'

    @classmethod
    def kick(self, purpose: AnswerMemberInfo):
        return f'🥊 Вы хотите выгнать {self.user_mention(purpose.purpose)} из организации {self.html(purpose.member.organ_name).escape()}?'

    @property
    def accert_kick(self):
        return '🥊 ' + self.user_mention(self.data.purpose) + f' был выгнан из организации "{self.organ_name}"'

    @property
    def cancel_kick(self):
        return '🥊 ' + self.user_name + f' передумал кикать'
         
    @classmethod
    def redact_titul(self):
        return f'✒️ Введите новый титул'

    def titul(self, old_titul: str | None = None, new_titul: str | None = None):
        if new_titul:
            result = f'получил титул "{self.html(new_titul).escape()}"'
        elif old_titul:
            result = f'лишился титула "{self.html(old_titul).escape()}"'
        return f'🎖️ {self.user_mention(self.data.purpose)} {result}'

    @classmethod
    def give(self, data: AnswerOrganGive):
        if data.purpose is None:
            raise ValueError('CORE response is missing the recipient')
        return f'👑 {self.user_mention(data.user)} передал организацию пользователю {self.user_mention(data.purpose)}'

    @classmethod
    def to_give(self, purpose: AnswerMemberInfo):        
        return f'👑 Вы хотите передать организацию "{self.html(purpose.member.organ_name).escape()}" пользователю {self.user_mention(purpose.user)}'

    @property
    def cancel_give(self):
        return '👑 ' + self.user_name + f' передумал передавать организацию "{self.organ_name}"'


EVENTS = {
    'organ_created': '🏛️ Организация создана',
    'organ_deleted': '🗑️ Организация удалена',
    'member_joined': '🤝 Вступление в организацию',
    'member_left': '🚪 Выход из организации',
    'member_kicked': '⛔ Исключение из организации',
    'member_account_removed': '🗑️ Аккаунт участника удалён',
    'rank_changed': '🎖️ Изменение ранга',
    'title_changed': '🏅 Изменение титула',
    'leadership_claimed': '👑 Захват власти',
    'leadership_transferred': '👑 Передача власти',
    'settings_changed': '⚙️ Изменение настроек',
    'settings_reset': '🔄 Сброс настроек',
}

ANNOUNCEMENT_PROMPT = 'Введите текст объявления (до 700 символов).'


SETTING_LABELS = {
    'hidden': 'Скрытая организация',
    'closen': 'Закрытое вступление',
    'start_rank': 'Начальный ранг',
    'name': 'Название',
    'emodzi': 'Эмодзи',
    'custom_emodzi_id': 'Пользовательский эмодзи',
    'description': 'Описание',
    'rank_names': 'Названия рангов',
    'redact_rank': 'Управление рангами',
    'redact_titul': 'Управление титулами',
    'kick': 'Исключение участников',
    'redact_setting': 'Изменение настроек',
    'send_announcement': 'Отправка объявлений',
}


def chronicle_date(value: str, *, detailed: bool = False) -> str:
    try:
        date = datetime.fromisoformat(value)
    except ValueError:
        return value[:64]
    if date.tzinfo is not None:
        date = date.astimezone(ZoneInfo('Europe/Moscow'))
    return date.strftime('%d.%m.%Y %H:%M' if detailed else '%d.%m.%Y')


def chronicle_value(value: object, limit: int) -> str:
    if value is None or value == '':
        return 'не задано'
    if isinstance(value, bool):
        return 'да' if value else 'нет'
    if isinstance(value, dict):
        text = ', '.join(f'{key}: {chronicle_value(item, limit)}' for key, item in value.items())
    elif isinstance(value, list):
        text = ', '.join(chronicle_value(item, limit) for item in value)
    else:
        text = ' '.join(str(value).split())
    return text if len(text) <= limit else text[:limit - 1] + '…'


def chronicle_changes(event: OrganEvent, *, detailed: bool) -> list[str]:
    details = event.details
    changes = details.get('changes')
    tags = details.get('changed_tags')
    if isinstance(changes, dict):
        if not detailed:
            return [f'Изменено настроек: {len(changes)}']
        lines = []
        for tag, values in changes.items():
            label = chronicle_value(SETTING_LABELS.get(tag, tag.replace('_', ' ')), 80)
            if isinstance(values, dict) and 'old' in values and 'new' in values:
                old = chronicle_value(values['old'], 150)
                new = chronicle_value(values['new'], 150)
                lines.append(f'{label}: {old} → {new}')
            else:
                lines.append(f'{label}: {chronicle_value(values, 150)}')
        return lines
    if isinstance(tags, list):
        if not detailed:
            return [f'Изменено настроек: {len(tags)}']
        return [f'Изменена настройка: {chronicle_value(SETTING_LABELS.get(tag, tag.replace("_", " ")), 80)}'
                for tag in tags if isinstance(tag, str)]

    transitions = (
        ('old_rank', 'new_rank', 'Ранг'),
        ('old_title', 'new_title', 'Титул'),
        ('old_leader_rank', 'new_rank_of_old_leader', 'Ранг прежнего главы'),
        ('old_rank_of_new_leader', 'new_leader_rank', 'Ранг нового главы'),
    )
    lines = []
    limit = 150 if detailed else 48
    for old_key, new_key, label in transitions:
        if old_key in details and new_key in details:
            old = chronicle_value(details[old_key], limit)
            new = chronicle_value(details[new_key], limit)
            lines.append(f'{label}: {old} → {new}')
        elif old_key in details and details[old_key] is not None:
            lines.append(f'{label} до события: {chronicle_value(details[old_key], limit)}')
    if 'rank' in details:
        lines.append(f"Ранг: {chronicle_value(details['rank'], limit)}")
    if details.get('reason'):
        lines.append(f"Причина: {chronicle_value(details['reason'], limit)}")
    return lines


def chronicle_person(user: AnswerUserBody | None, user_id: int | None) -> str:
    if user:
        icon = BaseText.html(user.emodzi or '👤').escape().emoji(user.custom_emodzi_id)
        return f'{icon} {BaseText.user_mention(user)}'
    return f'👤 #{user_id}' if user_id is not None else ''


def chronicle_summary(event: OrganEvent) -> str:
    actor_id = event.actor.user_id if event.actor else event.actor_user_id
    target_id = event.target.user_id if event.target else event.target_user_id
    actor = chronicle_person(event.actor, actor_id)
    target_user = event.target or (event.actor if actor_id == target_id else None)
    target = chronicle_person(target_user, target_id)
    subject = actor or target
    member = f' участника «{target}»' if target else ''
    details = event.details

    match event.event_type:
        case 'rank_changed':
            old_rank, new_rank = details.get('old_rank'), details.get('new_rank')
            if type(old_rank) is int and type(new_rank) is int:
                if actor and old_rank != new_rank:
                    action = 'повысил' if new_rank < old_rank else 'понизил'
                    return f'{actor} {action} ранг{member} с {old_rank}-го до {new_rank}-го.'
                return f'Ранг{member} изменился с {old_rank}-го до {new_rank}-го.'
            return f'{actor} изменил ранг{member}.' if actor else f'Изменился ранг{member}.'
        case 'title_changed':
            old = escape(chronicle_value(details.get('old_title'), 48))
            new = escape(chronicle_value(details.get('new_title'), 48))
            if actor:
                return f'{actor} изменил титул{member}: {old} → {new}.'
            return f'Титул{member} изменился: {old} → {new}.'
        case 'member_joined':
            return f'{subject} вступил в организацию.' if subject else 'В организацию вступил новый участник.'
        case 'member_left':
            return f'{subject} покинул организацию.' if subject else 'Участник покинул организацию.'
        case 'member_kicked':
            return f'{actor} исключил из организации{member}.' if actor else f'Из организации исключили{member}.'
        case 'member_account_removed':
            return f'Аккаунт{member} удалён.'
        case 'leadership_claimed':
            return f'{subject} возглавил организацию.' if subject else 'В организации сменился глава.'
        case 'leadership_transferred':
            if actor and target:
                return f'{actor} передал руководство организацией участнику «{target}».'
            return f'{target} возглавил организацию.' if target else 'Руководство организацией передано.'
        case 'organ_created':
            return f'{subject} создал организацию.' if subject else 'Организация создана.'
        case 'organ_deleted':
            return f'{actor} удалил организацию.' if actor else 'Организация удалена.'
        case 'settings_changed':
            return f'{actor} изменил настройки организации.' if actor else 'Настройки организации изменены.'
        case 'settings_reset':
            return f'{actor} сбросил настройки организации.' if actor else 'Настройки организации сброшены.'
        case _:
            return ''


def chronicle_entry(event: OrganEvent, *, detailed: bool = False) -> str:
    date = chronicle_date(event.occurred_at, detailed=detailed)
    label = EVENTS.get(event.event_type, '📌 Событие организации')
    heading = f'<b>{label}</b> · {escape(date)}'
    lines = []
    summary = chronicle_summary(event)
    if summary:
        lines.append(summary)
    if event.inviter:
        inviter = chronicle_person(event.inviter, event.inviter.user_id)
        lines.append(f'Приглашение отправил {inviter}.')
    has_rank_transition = all(key in event.details for key in ('old_rank', 'new_rank'))
    if event.event_type != 'title_changed' and not (event.event_type == 'rank_changed' and has_rank_transition):
        changes = '\n'.join(chronicle_changes(event, detailed=detailed))
        limit = 2200 if detailed else 220
        if len(changes) > limit:
            changes = changes[:limit - 1].rstrip() + '…'
        if changes:
            lines.append(escape(changes))
    if not lines:
        return heading
    body = '\n'.join(lines)
    return f'{heading}\n<blockquote>{body}</blockquote>'


def chronicle_event(event: OrganEvent) -> str:
    name = escape(event.organ_name)
    return f'<b>📜 Летопись · {name}</b>\n\n{chronicle_entry(event, detailed=True)}'


def announcement_preview(text: str) -> str:
    return f'<b>Предпросмотр объявления</b>\n\n{escape(text)}'
