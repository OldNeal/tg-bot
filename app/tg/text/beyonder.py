from datetime import datetime, timedelta, timezone
from math import ceil

from app.tg.text.base import Templates, BaseText
from app.validate.core import AdvancementHistory, AnswerTimeInfo, AnswerBeyonderInfo, AnswerStudyMethodAction, Points, Sequence

ADVANCEMENT_LABELS = {
    'add': '🧪 Приём зелья',
    'up': '🚀 Продвижение',
    'down': '⬇️ Понижение последовательности',
    'kill': '☠️ Потеря контроля',
}

class BeyonderText(BaseText):
    drink_template = Templates(templates_file_name='drink.txt')
    upseq_template = Templates(templates_file_name='upseq.txt')
    downseq_template = Templates(templates_file_name='downseq.txt')
    kill_template = Templates(templates_file_name='kill.txt')

    def __init__(self, data: AnswerBeyonderInfo | AnswerStudyMethodAction):
        self.data = data
  
    @property
    def drink(self):
        return self.drink_template.random().format_map(self.data.model_dump())

    @property
    def upseq(self):
        return self.upseq_template.random().format_map(self.data.model_dump())
    
    @property
    def downseq(self):
        return self.downseq_template.random().format_map(self.data.model_dump())
    
    @property
    def accert_kill(self):
        return self.kill_template.random().format_map(self.data.model_dump())

    def kill(self, tg_id: int, is_admin: bool):
        telegram = self.data.user.telegram
        if (telegram and telegram.tg_id == tg_id) or not is_admin:
            return f'☠️ {self.html('Вы').openmessage(tg_id)} хотите потерять контроль?'
        return f'☠️ {self.html('Вы').openmessage(tg_id)} хотите, чтобы потусторонний {self.user_mention(self.data.purpose)} потерял контроль?'
    
    @property
    def cancel_kill(self):
        return f'{self.user_mention(self.data.purpose)} смог успокоиться и не потерять контроль'
    
    @classmethod
    def advancement_history(cls, data: AdvancementHistory, page: int, max_page: int):
        title = cls.html('📜 История продвижения').bold()
        if not data.entries:
            return cls.html.joined([title, 'Записей пока нет.'])
        if max_page > 1:
            title += f' {cls.page_text(page, max_page)}'
        entries = []
        for entry in data.entries:
            date = datetime.fromisoformat(entry.occurred_at).strftime('%d.%m.%Y')
            heading = cls.html(date).bold()
            label = ADVANCEMENT_LABELS.get(entry.operation)
            if label:
                heading += f' · {label}'
            lines = [heading]
            if entry.old or entry.new:
                old = cls.advancement_sequence(entry.old) if entry.old else 'Обычный смертный'
                new = cls.advancement_sequence(entry.new) if entry.new else 'Обычный смертный'
                lines.append(cls.html(f'{old} → {new}').blockquote())
            if entry.note:
                lines.append(cls.html(entry.note).escape())
            entries.append(cls.html.joined(lines))
        return cls.html.joined([title, *entries], sep='\n\n')

    @classmethod
    def advancement_sequence(cls, sequence: Sequence):
        label = f'{sequence.path} · {sequence.seq}'
        if sequence.number >= 0:
            label = f'{sequence.path} · {sequence.number} — {sequence.seq}'
        return cls.html(label).escape()

    @classmethod
    def time_info(self, data: AnswerTimeInfo):
        time = timedelta(seconds=data.total_seconds)
        total_seconds = max(0, ceil(time.total_seconds()))
        hours, seconds = divmod(total_seconds, 3600)
        minutes, seconds = divmod(seconds, 60)
        if time.total_seconds() > 0:
            time_text = '⏳ Осталось '
            if time.days <= 0:
                if hours > 0:
                    time_text += f'{hours} ч. '
                if minutes > 0:
                    time_text += f'{minutes} мин. '
                if seconds > 0:
                    time_text += f'{seconds} сек.'
            else:
                time_text += f'дней: {time.days}'
        elif data.is_upseq:
            time_text = '🚀 Может продвинуться'
        else:
            time_text = '⚗️ Переварил зелье'
        texts = [f'📅 Послед. продвижение: {datetime.fromisoformat(data.last_upseq).date()}']
        if data.is_upseq and data.total_seconds > 0:
            texts.append(f'⚡ След. продвижение: {datetime.fromisoformat(data.next_upseq).date()}')
        return self.user_mention(data.purpose) + self.html.joined(texts + [time_text]).blockquote()
    
    @property
    def time_redact(self):
        time = timedelta(seconds=self.data.seconds)
        total_seconds = max(0, ceil(time.total_seconds()))
        hours, seconds = divmod(total_seconds, 3600)
        minutes, seconds = divmod(seconds, 60)
        if time.days <= 0:
            time_text = ''
            if hours > 0:
                time_text += f'{hours} ч. '
            if minutes > 0:
                time_text += f'{minutes} мин. '
            if seconds > 0:
                time_text += f'{seconds} сек. '
        else:
            time_text = f'{time.days} дн.'
        return self.user_mention(self.data.purpose) + self.html.joined([
            f'📅 Старая дата: {datetime.fromisoformat(self.data.old_time).date()}',
            f'⚡ Новая дата: {datetime.fromisoformat(self.data.new_time).date()}',
            f'{'➖ Убрано' if self.data.operator == '-' else '➕ Добавлено'} {f'дней: {time.days}' if time.days > 0 else time_text}',
        ]).blockquote()
    
    @property
    def time_replace(self):
        return self.user_mention(self.data.purpose) + self.html.joined([
            f'📅 Старая дата: {datetime.fromisoformat(self.data.old_time).date()}',
            f'⚡ Новая дата: {datetime.fromisoformat(self.data.new_time).date()}'
        ]).blockquote()

    @classmethod
    def method_action_studied(self, data: AnswerStudyMethodAction):
        time = timedelta(seconds=data.time.seconds)
        total_seconds = max(0, ceil(time.total_seconds()))
        hours, seconds = divmod(total_seconds, 3600)
        minutes, seconds = divmod(seconds, 60)
        if time.days <= 0:
            time_text = ''
            if hours > 0:
                time_text += f'{hours} ч. '
            if minutes > 0:
                time_text += f'{minutes} мин. '
            if seconds > 0:
                time_text += f'{seconds} сек. '
        else:
            time_text = f'{time.days} дн.'
        text = f'📖 {self.user_mention(data.purpose)} '
        if 0 < data.points.study_method_action < 1:
            text += f'изучил метод действия на {data.points.study_method_action*100:.2f}% '
        elif data.points.study_method_action == 0:
            text += 'не изучил метод действия'
        else:
            text += f'полностью изучил метод действия '
        if len(time_text) > 0:
            text += f'и сократил время продвижения на {time_text}'
        return text
    
    def info_for(self, tg_id: int | None = None):
        beyonder = [f'🔮 Обычный смертный']
        user = self.data.purpose.telegram

        if self.data.beyonder:
            if self.data.beyonder.seq > 0:
                beyonder = [f'🔮 Путь: {self.html(self.data.beyonder.path_name).escape()}',
                f'🧪 Последовательность: {self.data.beyonder.seq} - {self.html(self.data.beyonder.seq_name).escape()}']
            elif self.data.beyonder.seq == 0:
                beyonder = [f'🎗 {self.html(self.data.beyonder.seq_name).escape()}']
            elif self.data.beyonder.seq < 0:
                beyonder = [f'🏵 {self.html(self.data.beyonder.seq_name).escape()}']
            if self.data.beyonder.seq >= 0:
                if 0 < self.data.points.study_method_action < 1:
                    beyonder.append(f'📚 Очков изучения: {self.data.points.study_points.new}')
                    beyonder.append(f'📖 Метод действия изучен на {self.data.points.study_method_action*100:.2f}%')
                elif self.data.points.study_method_action == 0:
                    beyonder.append(f'📖 Метод действия не изучен')
                else:
                    beyonder.append('📖 Метод действия изучен полностью')

        madness = self.data.madness
        if user and user.tg_id == tg_id and madness is not None:
            threshold = madness.threshold if madness.threshold is not None else '—'
            beyonder.append(f'🌀 Безумие: {madness.points} / {threshold}')
            beyonder.extend(self.madness_details(madness))
            if madness.threshold is not None and madness.points >= madness.threshold and madness.protected_until:
                until = datetime.fromisoformat(madness.protected_until.replace('Z', '+00:00'))
                if until.tzinfo is None:
                    until = until.replace(tzinfo=timezone.utc)
                if until > datetime.now(timezone.utc):
                    beyonder.append(f'🛡 Защита до: {until.astimezone(timezone.utc).strftime("%d.%m.%Y %H:%M UTC")}')

        identity = [f'🏷 ID: {self.data.purpose.user_id}']
        if user:
            identity = [
                f'🏷 ID: {user.tg_id} ({self.data.purpose.user_id})',
                f'🔗 Имя пользователя: {self.html(user.username or '❌').escape().openmessage(user.tg_id)}',
            ]
        return self.user_mention(self.data.purpose) + self.html(self.html.joined(identity + beyonder)).blockquote()
    
    @property
    def info(self):
        return self.info_for()

    @staticmethod
    def madness_details(state):
        from html import escape
        stage = getattr(state, 'stage', None)
        lines = [f'Стадия: {escape(stage)}'] if stage else []
        lines.extend(f'• {escape(effect)}' for effect in getattr(state, 'effects', ()))
        return lines

    @classmethod
    def meditation_result(cls, data):
        return (f'🧘 Медитация завершена. Снято безумия: {data.removed}.\n'
                f'Потрачено очков активности: {data.spent}. Осталось: {data.activity_points}.\n'
                f'Текущее безумие: {data.madness.points}.' +
                ''.join(f'\n{line}' for line in cls.madness_details(data.madness)))

    def list(self, max_page: int, page: int, count: int):
        return f'📊 Статистика пути "{self.html(f'{self.html(self.data.path.emodzi or '🎗️').escape().emoji(self.data.path.custom_emodzi_id)} {self.html(self.data.path.name).escape()}')}" {f'[{page+1}/{max_page} стр.]' if max_page > 1 else ''}' + self.html.joined([
            f'🏵 ВД: {self.user_mention(self.data.ga.user) if self.data.ga else '❌'}',
            f'🧪 Потусторонних: {count}'
        ]).blockquote()

    @classmethod
    def promotion_changes(cls, preview):
        changes = [
            ('⚗️ Последовательность', preview.old_seq, preview.new_seq),
            ('🌀 Безумие', preview.points_before, preview.points_after),
            ('📈 Ежедневный рост', preview.growth_before, preview.growth_after),
            ('📉 Успокоение', preview.calming_before, preview.calming_after),
            ('🚨 Порог безумия', preview.threshold_before, preview.threshold_after),
        ]
        lines = [f'{label} · {before} → {after}' for label, before, after in changes if before != after]
        if preview.path_changed:
            lines.append('Смена пути добавляет безумие и повышает ежедневный рост.')
        return (cls.html('📜 Последствия продвижения').bold() + '\n'
                + cls.html('\n'.join(lines)).escape().blockquote() + '\n'
                + '🛡 Защита от потери контроля на 24 часа.')
