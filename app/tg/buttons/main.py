from app.tg.callback.account_link import DiscordUnlinkCall, MainDiscordLinkCall
from aiogram.types import CopyTextButton, InlineKeyboardButton, InlineKeyboardMarkup, DisabledButton
from aiogram.enums import ButtonStyle

from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.callback.achievement import AchievementPageCall
from app.tg.callback.beyonder import BeyonderInfoByIdCall
from app.tg.callback.buffs import BuffPageCall
from app.tg.callback.chat import ChatInfoCall
from app.tg.callback.main import (
    MainBackCall,
    MainInfoByIdCall,
    MainInfoPhotoCall,
    MainUserInfoCall,
    MainUserDiscordCall,
    MainUserDeleteCall,
    MainUserSettingsCall,
    MainUserSettingsRedactCall,
    MainUserSettingsDefaultCall,
    MainUserSettingsModeCall,
    MainUserSettingsGroupCall,
    MainUserSettingsGroupDefaultCall,
    MainUserSettingEditCall,
    MainUsersCall,
    MainUsersContextPageCall,
    MainUsersSearchCall,
    MainUsersSearchFieldCall,
    MyStateCall,
)
from app.tg.callback.organ import OrganMemberByIdCall, OrganMemberFromInfoCall
from app.tg.callback.recruit import RecruitCall
from app.tg.callback.items import ItemInventoryCall
from app.tg.callback.llm_chat import LLMChatStartCall
from app.tg.callback.promocode import PromoCodeCall
from app.tg.callback.question import QuestionRandomCall
from app.tg.text.base import BaseText
from app.tg.text.emodzi import Emodzi
from app.validate.core import AnswerProfileInfo, AnswerUserBody
from app.tg.settings import is_setting_available, selected_setting_group, values_by_tag
from app.tg.user_search import USER_SEARCH_FIELDS
from app.validate.achievement import AchievementOrigin


class MainIKB(BotIKB):
    search_fields = USER_SEARCH_FIELDS

    def start(self):
        self.builder.button(text='🧪 Выбрать путь', callback_data=MenuCall(where='path', tg_id=self.tg_id))
        self.builder.button(text='❔ Ответить на вопрос', callback_data=QuestionRandomCall(tg_id=self.tg_id))
        self.builder.button(text='🧭 Открыть меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def menu(self, show_chat: bool = False):
        self.builder.button(text='👤 Аккаунт', callback_data=MenuCall(where='user', tg_id=self.tg_id))
        self.builder.button(text='📦 Предметы', callback_data=MenuCall(where='items', tg_id=self.tg_id))
        self.builder.button(
            text='🏆 Достижения',
            callback_data=AchievementPageCall(tg_id=self.tg_id, show_all=True, origin=AchievementOrigin.MENU),
        )
        self.builder.button(text='🛒 Магазин', callback_data=MenuCall(where='shop', tg_id=self.tg_id))
        self.builder.button(text='🎟 Промокод', callback_data=PromoCodeCall(action='activate_menu', tg_id=self.tg_id))
        self.builder.button(text='🏛️ Организации', callback_data=MenuCall(where='organ', tg_id=self.tg_id))
        self.builder.button(text='📰 Газеты', callback_data=MenuCall(where='newspaper', tg_id=self.tg_id))
        self.builder.button(text='📚 Вики', callback_data=MenuCall(where='wiki', tg_id=self.tg_id))
        self.builder.button(text='📯 Викторина', callback_data=MenuCall(where='question', tg_id=self.tg_id))
        self.builder.button(text='👥 Пользователи', callback_data=MenuCall(where='users', tg_id=self.tg_id))
        self.builder.button(text='📊 Статистика', callback_data=MenuCall(where='stats', tg_id=self.tg_id))
        self.builder.button(text='🤖 Спросить ИИ', callback_data=LLMChatStartCall(tg_id=self.tg_id))
        self.builder.button(text='❔ Справка', callback_data=MenuCall(where='help', tg_id=self.tg_id))
        self.builder.adjust(1, 2, 2, 2, 2, 2, 2)
        if show_chat:
            self.builder.row(InlineKeyboardButton(text='💬 Чат', callback_data=ChatInfoCall(tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def info(
        self, data: AnswerProfileInfo, *, from_member: bool = False, back_callback=None,
        is_admin: bool = False, can_invite: bool = False,
    ):
        purpose = data.purpose
        telegram = purpose.telegram if purpose else None
        info_user = purpose or data.user
        info_telegram = info_user.telegram if info_user else None
        def button(text, callback):
            return InlineKeyboardButton(text=text, callback_data=callback.pack())

        cards = []
        if purpose and not from_member and data.member:
            cards.append(button('🏛 Участник', OrganMemberFromInfoCall(user_id=purpose.user_id, tg_id=self.tg_id)))
        if telegram:
            cards.append(button('🔮 Потусторонний', BeyonderInfoByIdCall(user_id=purpose.user_id, tg_id=self.tg_id, origin='info')))
        if cards:
            self.builder.row(*cards)
        if can_invite and data.member is None:
            self.builder.row(button('📨 Пригласить в организацию', RecruitCall(
                action='invite', scope='p', ref=str(info_user.user_id), tg_id=self.tg_id,
            )))

        if info_telegram and info_telegram.tg_id == self.tg_id:
            self.builder.row(
                button('✨ Эффекты', MenuCall(where='buffs', tg_id=self.tg_id)),
                button('🎒 Инвентарь', ItemInventoryCall(tg_id=self.tg_id)),
            )
            self.builder.row(button('🏆 Достижения', AchievementPageCall(tg_id=self.tg_id, origin=AchievementOrigin.INFO)))
        elif is_admin and info_user:
            self.builder.row(button('✨ Эффекты', BuffPageCall(tg_id=self.tg_id, user_id=info_user.user_id)))
        self.builder.row(button('🖼 Фото-карточка', MainInfoPhotoCall(user_id=info_user.user_id, tg_id=self.tg_id)))
        self.builder.row(button('👤 Аккаунт', MainUserInfoCall(user_id=data.user.user_id, tg_id=self.tg_id)))
        if from_member and purpose:
            self.builder.row(button('↩️ Назад', back_callback or OrganMemberByIdCall(user_id=purpose.user_id, tg_id=self.tg_id)))
        return self.builder.as_markup()

    def user_info(self, data: AnswerProfileInfo, *, show_discord: bool = False):
        purpose = data.purpose
        telegram = purpose.telegram if purpose else None
        if telegram is None:
            return self.builder.as_markup()

        discord_linked = purpose.discord is not None
        if discord_linked:
            telegram_call = MainUserInfoCall(user_id=purpose.user_id, tg_id=self.tg_id)
            discord_call = MainUserDiscordCall(user_id=purpose.user_id, tg_id=self.tg_id)
            self.builder.row(
                InlineKeyboardButton(
                    text='Telegram' if show_discord else '✅ Telegram',
                    icon_custom_emoji_id=str(Emodzi.TELEGRAM_ICON_ID),
                    callback_data=telegram_call.pack() if show_discord else None,
                    disabled=None if show_discord else DisabledButton(),
                ),
                InlineKeyboardButton(
                    text='✅ Discord' if show_discord else 'Discord',
                    icon_custom_emoji_id=str(Emodzi.DISCORD_ICON_ID),
                    callback_data=None if show_discord else discord_call.pack(),
                    disabled=DisabledButton() if show_discord else None,
                ),
            )
        self.builder.button(
                text='🪪 Карточка',
                callback_data=MainInfoByIdCall(user_id=purpose.user_id, tg_id=self.tg_id),
            )
        if telegram.tg_id == self.tg_id:
            if purpose.discord is None:
                self.builder.button(
                    text='🔗 Привязать Discord',
                    callback_data=MainDiscordLinkCall(tg_id=self.tg_id),
                )
            elif show_discord:
                self.builder.button(
                    text='🔓 Отвязать Discord',
                    callback_data=DiscordUnlinkCall(tg_id=self.tg_id, discord_id=purpose.discord.ds_id),
                )
            self.builder.button(
                text='⚙️ Настройки',
                callback_data=MainUserSettingsCall(tg_id=self.tg_id),
            )
            self.builder.button(
                            text='🗑 Удалить аккаунт',
                            callback_data=MainUserDeleteCall(user_id=purpose.user_id, tg_id=self.tg_id),
                        )
        return self.builder.adjust(*(2, 1) if discord_linked else (1,)).as_markup()

    def confirm_discord_unlink(self, user_id: int, discord_id: int):
        self.builder.button(
            text='✅ Да, отвязать',
            callback_data=DiscordUnlinkCall(tg_id=self.tg_id, discord_id=discord_id, confirmed=True),
        )
        self.builder.button(
            text='❌ Нет, отмена',
            callback_data=MainUserDiscordCall(tg_id=self.tg_id, user_id=user_id),
        )
        return self.builder.adjust(2).as_markup()

    def user_settings_editor(self, groups, group_tag: str | None = None, *, discord_linked: bool):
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
                    callback_data=MainUserSettingEditCall(tag=parameter.tag, tg_id=self.tg_id),
                )
        self.builder.adjust(2)
        self.setting_groups(
            groups, selected.tag if selected else None,
            lambda tag: MainUserSettingsGroupCall(tag=tag, tg_id=self.tg_id),
            reset_callback=MainUserSettingsGroupDefaultCall(tag=selected.tag, tg_id=self.tg_id) if selected else None,
        )
        if not discord_linked and (selected is None or selected.tag == 'main'):
            self.builder.row(InlineKeyboardButton(text='Привязать аккаунт', callback_data=MainDiscordLinkCall(tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='🔩 Сбросить все настройки', callback_data=MainUserSettingsDefaultCall(is_all=True, tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='🧾 Редактировать через JSON', callback_data=MainUserSettingsModeCall(is_json=True, tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='↩️ К аккаунту', callback_data=MenuCall(where='user', tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def user_settings_json(self):
        self.builder.button(
            text='⚙️ Редактировать кнопками',
            callback_data=MainUserSettingsModeCall(is_json=False, tg_id=self.tg_id),
        )
        self.builder.button(
            text='✏️ Изменить через JSON',
            callback_data=MainUserSettingsRedactCall(tg_id=self.tg_id),
        )
        self.builder.button(
            text='🔩 Сбросить',
            callback_data=MainUserSettingsDefaultCall(is_all=True, tg_id=self.tg_id),
        )
        self.builder.button(
            text='↩️ К аккаунту',
            callback_data=MenuCall(where='user', tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()

    def user_settings_text_prompt(self, tag: str | None = None, is_resettable: bool = False):
        if tag:
            self.builder.button(
                text='🔩 Сбросить параметр',
                callback_data=MainUserSettingsDefaultCall(tag=tag, tg_id=self.tg_id),
            )
        self.builder.button(
            text='↩️ К настройкам',
            callback_data=MainUserSettingsModeCall(is_json=False, tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()

    def back(self, where: str):
        return self.builder.button(text='↩️ Назад', callback_data=MainBackCall(where=where, tg_id=self.tg_id)).as_markup()

    def back_to_list(self):
        return self.builder.button(text='↩️ Назад', callback_data=MainUsersCall(tg_id=self.tg_id)).as_markup()

    def my_state(self):
        self.builder.button(text='🔄️ Обновить', callback_data=MyStateCall(tg_id=self.tg_id))
        return self.builder.as_markup()

    def users(self, users: list[AnswerUserBody], page: int, max_page: int, *, context_ref: str):
        for user in users:
            self.builder.button(
                text=f'{user.emodzi if user.emodzi else '👤'} {BaseText.answer_user_name(user)[:24]}',
                icon_custom_emoji_id=user.custom_emodzi_id,
                callback_data=MainUserInfoCall(
                    user_id=user.user_id,
                    tg_id=self.tg_id,
                ),
            )
        self.builder.adjust(1)

        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(
                        text='⏪',
                        callback_data=MainUsersContextPageCall(page=page_back if page_back > 0 else 0, context_ref=context_ref, tg_id=self.tg_id).pack(),
                    ))
                pages.append(InlineKeyboardButton(
                    text='⬅️',
                    callback_data=MainUsersContextPageCall(page=page - 1, context_ref=context_ref, tg_id=self.tg_id).pack(),
                ))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(
                        text='⏪',
                        disabled=DisabledButton(),
                    ))
                pages.append(InlineKeyboardButton(
                    text='⬅️',
                    disabled=DisabledButton(),
                ))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(
                    text='➡️',
                    callback_data=MainUsersContextPageCall(page=page + 1, context_ref=context_ref, tg_id=self.tg_id).pack(),
                ))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(
                        text='⏩',
                        callback_data=MainUsersContextPageCall(page=page_next if page_next < max_page - 1 else max_page - 1, context_ref=context_ref, tg_id=self.tg_id).pack(),
                    ))
            else:
                pages.append(InlineKeyboardButton(
                    text='➡️',
                    disabled=DisabledButton(),
                ))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(
                        text='⏩',
                        disabled=DisabledButton(),
                    ))
        if pages:
            self.builder.row(*pages)
        self.builder.row(InlineKeyboardButton(
            text='🔎 Поиск',
            callback_data=MainUsersSearchCall(tg_id=self.tg_id).pack(),
        ))
        self.builder.row(InlineKeyboardButton(
            text='↩️ В меню',
            callback_data=MenuCall(where='main', tg_id=self.tg_id).pack(),
        ))
        return self.builder.as_markup()

    def users_search_fields(self):
        for field, label in self.search_fields.items():
            self.builder.button(
                text=label,
                callback_data=MainUsersSearchFieldCall(
                    field=field,
                    tg_id=self.tg_id,
                ),
            )
        self.builder.adjust(1)
        self.builder.row(InlineKeyboardButton(
            text='↩️ К списку',
            callback_data=MainUsersCall(tg_id=self.tg_id).pack(),
        ))
        return self.builder.as_markup()

    def confirm_user_delete(self, user_id: int):
        return InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(
                text='✅ Да, удалить',
                callback_data=MainUserDeleteCall(
                    user_id=user_id,
                    confirmed=True,
                    tg_id=self.tg_id,
                ).pack(),
            ),
            InlineKeyboardButton(
                text='❌ Нет, отмена',
                callback_data=MainUserDeleteCall(
                    user_id=user_id,
                    confirmed=False,
                    tg_id=self.tg_id,
                ).pack(),
            ),
        ]])
