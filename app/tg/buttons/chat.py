from aiogram.types import InlineKeyboardButton
from app.tg.buttons.base import BotIKB
from app.tg.callback.base import MenuCall
from app.tg.callback.chat import (
    ChatSettingsRedactCall, ChatSettingsDefaultCall,
    ChatSettingsModeCall, ChatSettingsGroupCall, ChatSettingsGroupDefaultCall,
    ChatSettingEditCall, ChatInfoCall, ChatDeleteCall,
)
from app.tg.settings import is_setting_available, selected_setting_group, values_by_tag


class ChatIKB(BotIKB):
    def card(self, show_settings: bool = True, chat_id: int | None = None):
        if show_settings:
            self.builder.button(text='⚙️ Настройки чата', callback_data=ChatSettingsModeCall(
                is_json=False, tg_id=self.tg_id,
            ))
        if chat_id is not None:
            self.builder.button(text='🗑 Удалить данные чата', callback_data=ChatDeleteCall(
                chat_id=chat_id, tg_id=self.tg_id,
            ))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(
            where='main', tg_id=self.tg_id,
        ))
        return self.builder.adjust(1).as_markup()

    def confirm_delete(self, chat_id: int):
        self.builder.button(text='🗑 Удалить', callback_data=ChatDeleteCall(
            chat_id=chat_id, confirmed=True, tg_id=self.tg_id,
        ))
        self.builder.button(text='Отмена', callback_data=ChatDeleteCall(
            chat_id=chat_id, confirmed=False, tg_id=self.tg_id,
        ))
        return self.builder.adjust(2).as_markup()

    def deleted(self):
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(
            where='main', tg_id=self.tg_id,
        ))
        return self.builder.as_markup()

    def chat_settings_editor(self, groups, group_tag: str | None = None):
        values = values_by_tag(groups)
        selected = selected_setting_group(groups, group_tag)
        for group in [selected] if selected else []:
            for parameter in group.parametrs:
                if parameter.is_hidden or not parameter.is_redact or not is_setting_available(parameter, values):
                    continue
                emoji = parameter.emodzi or group.emodzi or '⚙️'
                custom_emoji_id = parameter.custom_emodzi_id or group.custom_emodzi_id
                self.builder.button(
                    text=f'{emoji} {parameter.name}'[:60],
                    icon_custom_emoji_id=custom_emoji_id,
                    callback_data=ChatSettingEditCall(tag=parameter.tag, tg_id=self.tg_id),
                )
        self.builder.adjust(2)
        self.setting_groups(
            groups, selected.tag if selected else None,
            lambda tag: ChatSettingsGroupCall(tag=tag, tg_id=self.tg_id),
            reset_callback=ChatSettingsGroupDefaultCall(tag=selected.tag, tg_id=self.tg_id) if selected else None,
        )
        self.builder.row(InlineKeyboardButton(text='🔩 Сбросить все настройки', callback_data=ChatSettingsDefaultCall(is_all=True, tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='🧾 Редактировать через JSON', callback_data=ChatSettingsModeCall(is_json=True, tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='↩️ К чату', callback_data=ChatInfoCall(tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def chat_settings_json(self):
        self.builder.button(
            text='⚙️ Редактировать кнопками',
            callback_data=ChatSettingsModeCall(is_json=False, tg_id=self.tg_id),
        )
        self.builder.button(
            text='✏️ Изменить через JSON',
            callback_data=ChatSettingsRedactCall(tg_id=self.tg_id),
        )
        self.builder.button(
            text='🔩 Сбросить',
            callback_data=ChatSettingsDefaultCall(is_all=True, tg_id=self.tg_id),
        )
        self.builder.button(text='↩️ К чату', callback_data=ChatInfoCall(tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def chat_settings_text_prompt(self, tag: str | None = None, is_resettable: bool = False):
        if tag:
            self.builder.button(
                text='🔩 Сбросить параметр',
                callback_data=ChatSettingsDefaultCall(tag=tag, tg_id=self.tg_id),
            )
        self.builder.button(
            text='↩️ К настройкам',
            callback_data=ChatSettingsModeCall(is_json=False, tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()
