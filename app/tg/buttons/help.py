from aiogram.types import InlineKeyboardButton

from app.core.schemas import SettingGroupMetadata, SettingTypeMetadata
from config import settings
from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.callback.help import BeyonderSistemCall, CmdListCall, SettingsHelpCall, HelpLLMCall, HelpLLMCancelCall, MadnessHelpCall

SETTING_TYPE_LABELS = {
    'user': 'Личные',
    'chat': 'Чат',
    'organ': 'Орг.',
    'news_paper': 'Газета',
}

class HelpIKB(BotIKB):
    def main(self):
        self.builder.button(text='🕹️ Список команд', callback_data=CmdListCall(tg_id=self.tg_id))
        self.builder.button(text='⚙️ Параметры настроек', callback_data=SettingsHelpCall(tg_id=self.tg_id))
        self.builder.button(text='⚗️ Система потусторонних', callback_data=BeyonderSistemCall(tg_id=self.tg_id))
        self.builder.button(text='🌀 Безумие', callback_data=MadnessHelpCall(tg_id=self.tg_id))
        self.builder.button(text='📖 Гайд на бота', url=settings.docs_url)
        self.builder.button(text='📰 Газета Старого Нила', url=settings.news_url)
        self.builder.button(text='🔒 Политика конфиденциальности', url=settings.privacy_url)
        self.builder.button(text='📄 Пользовательское соглашение', url=settings.terms_url)
        self.builder.button(text='🤖 Спросить ИИ', callback_data=HelpLLMCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(2, 2, 2, 2, 1).as_markup()

    def settings_help(
        self,
        types: dict[str, SettingTypeMetadata],
        groups: dict[str, SettingGroupMetadata],
        setting_type: str | None,
        group_tag: str | None,
    ):
        self.builder.row(*[
            InlineKeyboardButton(
                text=f'{group.emodzi or "⚙️"} {group.name}',
                callback_data=SettingsHelpCall(tg_id=self.tg_id, setting_type=setting_type, group=tag).pack(),
            )
            for tag, group in groups.items()
            if tag != group_tag
        ], width=2)
        if types:
            self.builder.row(*[
                InlineKeyboardButton(
                    text=f'{info.emodzi} {SETTING_TYPE_LABELS.get(tag, info.name)}',
                    style='primary' if tag == setting_type else None,
                    callback_data=SettingsHelpCall(
                        tg_id=self.tg_id,
                        setting_type=tag,
                        group=group_tag if tag == setting_type else None,
                    ).pack(),
                )
                for tag, info in types.items()
            ], width=len(types))
        self.builder.row(InlineKeyboardButton(
            text='↩️ Назад',
            callback_data=MenuCall(where='help', tg_id=self.tg_id).pack(),
        ))
        return self.builder.as_markup()

    def cmds(self):
        self.builder.button(text='↩️ Назад', callback_data=MenuCall(where='help', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def llm_prompt(self):
        self.builder.button(text='↩️ В справку', callback_data=HelpLLMCancelCall(tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def llm_answer(self):
        self.builder.button(text='🤖 Задать ещё вопрос', callback_data=HelpLLMCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ В справку', callback_data=MenuCall(where='help', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def beyonder_sistem(self):
        self.builder.button(text='↩️ Назад', callback_data=MenuCall(where='help', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
