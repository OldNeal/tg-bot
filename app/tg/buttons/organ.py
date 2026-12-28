from app.tg.callback.recruit import RecruitCall
from aiogram.types import CopyTextButton, InlineKeyboardButton, InlineKeyboardMarkup, DisabledButton

from app.core.schemas import AnswerOrganChronicle, AnswerOrganQuestRanking
from app.tg.buttons.base import BotIKB, MenuCall, CancelCall
from app.tg.callback.base import BaseCall
from app.tg.callback.organ import (OrganBackCall, 
                                        OrganSettingParametrCall, 
                                        OrganSettingRedactCall, 
                                        OrganSettingModeCall, 
                                        OrganSettingGroupCall,
                                        OrganSettingGroupDefaultCall,
                                        OrganSettingParametrBooleanCall, 
                                        OrganSettingParametrDefaultCall,
                                        OrganSettingSubparameterCall,
                                        OrganSettingEditCall,
                                        OrganSettingModeCall,
                                        OrganInfoCall,
                                        OrganInfoFromMemberCall,
                                        OrganInfoFromListCall,
                                        OrganCardContextCall,
                                        OrganCardMembersCall,
                                        OrganCardDescCall,
                                        OrganMemberCall,
                                        OrganMemberByIdCall,
                                        OrganMemberFromMembersCall,
                                        OrganInfoDescCall,
                                        OrganInfoMembersCall,
                                        OrganKickCall,
                                        OrganRankRedactCall,
                                        OrganSettingCall,
                                        OrganTitulRedactCall,
                                        OrganExitCall,
                                        OrganLoginCall,
                                        OrganTitulDeleteCall,
                                        OrganListContextPageCall,
                                        OrganCaptureCall,
                                        OrganGiveCall,
                                        OrganMembersContextPageCall,
                                        OrganSearchCall,
                                        OrganCreateCall,
                                        OrganMyCall,
                                        OrganDeleteCall,
                                        OrganFeatureAction,
                                        OrganFeatureCall)
from app.tg.callback.buffs import OrganBuffPageCall
from app.tg.callback.back_values import OrganBackValues
from app.tg.callback.main import MainInfoByIdCall, MainInfoFromMemberCall, MainInfoFromListMemberCall
from app.tg.deep.base import MenuDeep, OrganFeatureDeep
from app.validate.core import OrganSettingValidate, AnswerMemberInfo, OrganInfo, AnswerOrganInfo
from app.tg.settings import is_setting_available, selected_setting_group, values_by_tag


class OrganIKB(BotIKB):    
    def back(self, where: str):
        return self.builder.button(text='↩️ Назад', callback_data=OrganBackCall(where=where, tg_id=self.tg_id)).as_markup()

    def back_menu(self):
        self.builder.button(text='❌ Отменить', callback_data=CancelCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ В меню', callback_data=OrganBackCall(where=OrganBackValues.menu, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
    
    def ogr_name(self, name: str, ogr: int = 30):
        return f'{name[:ogr+1]}...' if len(name) > ogr else f'{name}'

    def info(self, data: AnswerOrganInfo, where: str | None = None, *, back_callback: str | None = None, card_ref: str | None = None, buff_ref: str | None = None) -> InlineKeyboardMarkup:
        organ_id = data.organ.id
        permissions = data.for_buttons
        is_own_organ = permissions is not None and permissions.is_member and organ_id == permissions.organ_id

        def button(text: str, callback: BaseCall) -> InlineKeyboardButton:
            return InlineKeyboardButton(text=text, callback_data=callback.pack())

        def section(text: str, action: OrganFeatureAction) -> InlineKeyboardButton:
            return button(text, OrganFeatureCall(action=action, object_id=organ_id, tg_id=self.tg_id))

        desc = OrganCardDescCall(organ_id=organ_id, context_ref=card_ref, tg_id=self.tg_id) if card_ref else OrganInfoDescCall(organ_id=organ_id, tg_id=self.tg_id)
        members = OrganCardMembersCall(organ_id=organ_id, context_ref=card_ref, tg_id=self.tg_id) if card_ref else OrganInfoMembersCall(organ_id=organ_id, tg_id=self.tg_id)
        self.builder.row(button('🪶 Описание', desc), button('👥 Участники', members))
        if permissions and is_own_organ:
            sections = [
                section('📜 Летопись', 'chronicle'),
                section('🎯 Квест недели', 'quest'),
                section('📦 Склады', 'warehouses'),
                button('✨ Эффекты', OrganBuffPageCall(context_ref=buff_ref or '', tg_id=self.tg_id)),
            ]
            if permissions.is_send_announcement:
                sections.append(section('📣 Объявления', 'announcements'))
            self.builder.row(*sections, width=2)
            if permissions.is_organ_invitation_list or permissions.is_review_application:
                self.builder.row(button('📨 Приглашения и заявки', RecruitCall(action='org_menu', tg_id=self.tg_id)))

        if permissions and not permissions.is_member and permissions.is_apply:
            self.builder.row(button('📝 Подать заявку', RecruitCall(action='apply', ref=str(organ_id), tg_id=self.tg_id)))

        if permissions and not permissions.is_member and permissions.is_join_organ:
            self.builder.row(button(
                '🚪 Вступить в организацию',
                OrganLoginCall(organ_id=organ_id, tg_id=self.tg_id),
            ))

        if permissions and is_own_organ:
            management = []
            if permissions.is_redact_setting:
                management.append(button('⚙️ Настройки', OrganSettingCall(tg_id=self.tg_id)))
            if permissions.is_capture:
                management.append(button('👑 Захватить власть', OrganCaptureCall(tg_id=self.tg_id)))
            if management:
                self.builder.row(*management)

            actions = [button('🚪 Выйти', OrganExitCall(tg_id=self.tg_id))]
            if permissions.is_delete and data.organ.member_counts == 1:
                actions.append(button(
                    '🗑️ Удалить организацию',
                    OrganDeleteCall(organ_id=organ_id, tg_id=self.tg_id),
                ))
            self.builder.row(*actions)

        if back_callback:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=back_callback))
        elif where:
            self.builder.row(button('↩️ Назад', OrganBackCall(where=where, tg_id=self.tg_id)))
        return self.builder.as_markup()

    def organs(self, organs: list[OrganInfo], page: int, max_page: int, where: str | None = None, *, context_ref: str):
        for organ in organs:
            callback = OrganLoginCall(organ_id=organ.id, tg_id=self.tg_id) if where == 'login' else OrganInfoFromListCall(organ_id=organ.id, page=page, context_ref=context_ref, tg_id=self.tg_id)
            emoji = '' if organ.custom_emodzi_id else f'{organ.emodzi or '🏛'} '
            self.builder.button(text=f'{emoji}{self.ogr_name(organ.name)}', icon_custom_emoji_id=organ.custom_emodzi_id, callback_data=callback)
        self.builder.adjust(1)
        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(text='⏪', callback_data=OrganListContextPageCall(page=page_back if page_back > 0 else 0, context_ref=context_ref, tg_id=self.tg_id).pack()))
                pages.append(InlineKeyboardButton(text='⬅️', callback_data=OrganListContextPageCall(page=page-1, context_ref=context_ref, tg_id=self.tg_id).pack()))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(text='➡️', callback_data=OrganListContextPageCall(page=page+1, context_ref=context_ref, tg_id=self.tg_id).pack()))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(text='⏩', callback_data=OrganListContextPageCall(page=page_next if page_next < max_page - 1 else max_page - 1, context_ref=context_ref, tg_id=self.tg_id).pack()))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)
        if where:
            self.builder.row(InlineKeyboardButton(text='✒️ Ввести запрос еще раз', callback_data=OrganSearchCall(tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='↩️ В меню', callback_data=OrganBackCall(where=OrganBackValues.menu, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()       

    def member(self, data: AnswerMemberInfo, *, from_info: bool = False, from_members: bool = False, back_callback: BaseCall | None = None):
        row = []
        telegram = data.purpose.telegram if data.purpose else None
        if telegram and data.member and data.for_buttons and data.member.organ_id == data.for_buttons.organ_id:
            if data.for_buttons.is_redact_rank and telegram.tg_id != self.tg_id:
                self.builder.button(text='➕ Повысить', callback_data=OrganRankRedactCall(operation='up', purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
                self.builder.button(text='➖ Понизить', callback_data=OrganRankRedactCall(operation='down', purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
                row.append(2)
            if data.for_buttons.is_redact_titul:
                self.builder.button(text='🎖️ Поменять титул', callback_data=OrganTitulRedactCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
            if data.for_buttons.is_give and telegram.tg_id != self.tg_id:
                self.builder.button(text='👑 Передать организацию', callback_data=OrganGiveCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
            if data.for_buttons.is_kick and telegram.tg_id != self.tg_id:
                self.builder.button(text='🚪 Выгнать', callback_data=OrganKickCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
        if (data.for_buttons and data.for_buttons.is_invite and not data.member and data.purpose
                and data.purpose.user_id != data.user.user_id):
            self.builder.button(text='📨 Пригласить в организацию', callback_data=RecruitCall(action='invite', ref=str(data.purpose.user_id), tg_id=self.tg_id))
            row.append(1)
        if telegram and not from_info:
            profile_callback = MainInfoFromMemberCall(user_id=data.purpose.user_id, tg_id=self.tg_id)
            if from_members and isinstance(back_callback, OrganMembersContextPageCall):
                profile_callback = MainInfoFromListMemberCall(user_id=data.purpose.user_id, page=back_callback.page, context_ref=back_callback.context_ref, tg_id=self.tg_id)
            self.builder.button(
                text='🪪 Главная карточка',
                callback_data=profile_callback,
            )
            row.append(1)
        if data.member and not from_members:
            self.builder.button(text='🏛 Карточка организации', callback_data=OrganInfoFromMemberCall(organ_id=data.member.organ_id, user_id=data.purpose.user_id, from_info=from_info, tg_id=self.tg_id))
            row.append(1)
        if from_info:
            self.builder.button(text='↩️ Назад', callback_data=MainInfoByIdCall(user_id=data.purpose.user_id, tg_id=self.tg_id))
            row.append(1)
        elif data.member:
            self.builder.button(text='↩️ Назад', callback_data=back_callback or OrganInfoMembersCall(organ_id=data.member.organ_id, tg_id=self.tg_id))
            row.append(1)
        return self.builder.adjust(*row).as_markup()

    def members(self, members: list[AnswerMemberInfo], page: int, max_page: int, organ_id: int, *, context_ref: str, card_ref: str | None = None):
        for mbr in members:
            telegram = mbr.purpose.telegram
            if telegram is None:
                continue
            name = mbr.purpose.name or telegram.fullname or telegram.username or 'Неизвестный'
            self.builder.button(text=f'{mbr.member.rank} - {self.ogr_name(name)} ({mbr.member.rank_name})', callback_data=OrganMemberFromMembersCall(user_id=mbr.purpose.user_id, page=page, context_ref=context_ref, tg_id=self.tg_id))
        self.builder.adjust(1)
        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(text='⏪', callback_data=OrganMembersContextPageCall(page=page_back if page_back > 0 else 0, context_ref=context_ref, tg_id=self.tg_id).pack()))
                pages.append(InlineKeyboardButton(text='⬅️', callback_data=OrganMembersContextPageCall(page=page-1, context_ref=context_ref, tg_id=self.tg_id).pack()))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(text='➡️', callback_data=OrganMembersContextPageCall(page=page+1, context_ref=context_ref, tg_id=self.tg_id).pack()))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(text='⏩', callback_data=OrganMembersContextPageCall(page=page_next if page_next < max_page - 1 else max_page - 1, context_ref=context_ref, tg_id=self.tg_id).pack()))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)
        back = OrganCardContextCall(organ_id=organ_id, context_ref=card_ref, tg_id=self.tg_id) if card_ref else OrganInfoCall(organ_id=organ_id, tg_id=self.tg_id)
        self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=back.pack()))
        return self.builder.as_markup()       

    def kick(self, purpose: AnswerMemberInfo, is_back: bool = False):
        telegram = purpose.purpose.telegram
        if telegram is None:
            return self.builder.as_markup()
        self.builder.button(text='✅ Да', callback_data=OrganKickCall(accert=True, purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
        if is_back:
            self.builder.button(text='❌ Нет', callback_data=OrganMemberCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
        else:
            self.builder.button(text='❌ Нет', callback_data=OrganKickCall(cancel=True, purpose_tg_id=telegram.tg_id, tg_id=self.tg_id))
        return self.builder.adjust(2).as_markup()

    def confirm_delete(self, organ_id: int):
        self.builder.button(text='✅ Да, удалить', callback_data=OrganDeleteCall(accert=True, organ_id=organ_id, tg_id=self.tg_id))
        self.builder.button(text='❌ Нет, отмена', callback_data=OrganDeleteCall(cancel=True, organ_id=organ_id, tg_id=self.tg_id))
        return self.builder.adjust(2).as_markup()

    def redact_titul(self, purpose_tg_id: int, is_back: bool = False):
        self.builder.button(text='🗑️ Удалить титул', callback_data=OrganTitulDeleteCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        if is_back:
            self.builder.button(text='❌ Отменить', callback_data=OrganMemberCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        else:
            self.builder.button(text='❌ Отменить', callback_data=CancelCall(tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def settings_values(self, is_back: bool, groups=None, group_tag: str | None = None):
        groups = groups or []
        values = values_by_tag(groups)
        selected = selected_setting_group(groups, group_tag)
        for group in [selected] if selected else []:
            for parameter in group.parametrs:
                if parameter.is_hidden or not parameter.is_redact or not is_setting_available(parameter, values):
                    continue
                if parameter.subparameters:
                    emoji = parameter.emodzi or group.emodzi or '⚙️'
                    self.builder.button(
                        text=f'{emoji} {parameter.name}'[:60],
                        icon_custom_emoji_id=parameter.custom_emodzi_id or group.custom_emodzi_id,
                        callback_data=OrganSettingSubparameterCall(tag=parameter.tag, tg_id=self.tg_id),
                    )
                    continue
                emoji = parameter.emodzi or group.emodzi or '⚙️'
                custom_emoji_id = parameter.custom_emodzi_id or group.custom_emodzi_id
                self.builder.button(
                    text=f'{emoji} {parameter.name}'[:60],
                    icon_custom_emoji_id=custom_emoji_id,
                    callback_data=OrganSettingEditCall(tag=parameter.tag, tg_id=self.tg_id),
                )
        self.builder.adjust(2)
        self.setting_groups(
            groups, selected.tag if selected else None,
            lambda tag: OrganSettingGroupCall(tag=tag, tg_id=self.tg_id),
            reset_callback=OrganSettingGroupDefaultCall(tag=selected.tag, tg_id=self.tg_id) if selected else None,
        )
        self.builder.row(InlineKeyboardButton(text='🔩 Сбросить все настройки', callback_data=OrganSettingParametrDefaultCall(is_all=True, tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='🧾 Редактировать через JSON', callback_data=OrganSettingModeCall(is_json=True, tg_id=self.tg_id).pack()))
        if is_back:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=OrganInfoCall(purpose_tg_id=self.tg_id, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def settings_json(self, is_back: bool = False):
        self.builder.button(text='⚙️ Редактировать кнопками', callback_data=OrganSettingModeCall(is_json=False, tg_id=self.tg_id))
        self.builder.button(text='✏️ Изменить через JSON', callback_data=OrganSettingRedactCall(tg_id=self.tg_id))
        self.builder.button(text='🔩 Сбросить все настройки', callback_data=OrganSettingParametrDefaultCall(is_all=True, tg_id=self.tg_id))
        if is_back:
            self.builder.button(text='↩️ К организации', callback_data=OrganInfoCall(purpose_tg_id=self.tg_id, tg_id=self.tg_id))
        else:
            self.builder.button(text='↩️ В меню организаций', callback_data=OrganBackCall(where=OrganBackValues.menu, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def settings_subparameters(self, parameter):
        for subparameter in parameter.subparameters or []:
            if subparameter.is_hidden or not subparameter.is_redact:
                continue
            self.builder.button(
                text=f'{subparameter.emodzi or "⚙️"} {subparameter.name}'[:60],
                icon_custom_emoji_id=subparameter.custom_emodzi_id,
                callback_data=OrganSettingSubparameterCall(
                    tag=parameter.tag,
                    subtag=subparameter.tag,
                    tg_id=self.tg_id,
                ),
            )
        self.builder.adjust(2)
        self.builder.row(InlineKeyboardButton(
            text='↩️ К настройкам',
            callback_data=OrganSettingCall(tg_id=self.tg_id).pack(),
        ))
        return self.builder.as_markup()

    def settings_subparameter_prompt(self, tag: str, subtag: str | None = None, has_default: bool = False):
        if subtag is not None:
            self.builder.button(
                text='🔩 Сбросить параметр',
                callback_data=OrganSettingParametrDefaultCall(tag=tag, subtag=subtag, tg_id=self.tg_id),
            )
        self.builder.button(
            text='↩️ К параметрам',
            callback_data=OrganSettingSubparameterCall(tag=tag, tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()

    def settings_text_prompt(self, tag: str | None = None, is_resettable: bool = False):
        if tag:
            self.builder.button(
                text='🔩 Сбросить параметр',
                callback_data=OrganSettingParametrDefaultCall(tag=tag, tg_id=self.tg_id),
            )
        self.builder.button(text='↩️ К настройкам', callback_data=OrganSettingModeCall(is_json=False, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def member_back(self, purpose_tg_id: int):
        self.builder.button(text='↩️ Назад', callback_data=OrganMemberCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
    
    def organ_back(self, organ_id: int, *, card_ref: str | None = None):
        back = OrganCardContextCall(organ_id=organ_id, context_ref=card_ref, tg_id=self.tg_id) if card_ref else OrganInfoCall(organ_id=organ_id, tg_id=self.tg_id)
        self.builder.button(text='↩️ Назад', callback_data=back)
        return self.builder.adjust(1).as_markup()
    
    def exit(self, organ_id: int | None = None):
        self.builder.button(text='✅ Да', callback_data=OrganExitCall(accert=True, tg_id=self.tg_id))
        if organ_id:
            self.builder.button(text='❌ Нет', callback_data=OrganInfoCall(organ_id=organ_id, tg_id=self.tg_id))
        else:
            self.builder.button(text='❌ Нет', callback_data=OrganExitCall(cancel=True, tg_id=self.tg_id))
        return self.builder.adjust(2).as_markup()

    def menu(self):
        self.builder.button(text='🃏 Моя организация', callback_data=OrganMyCall(tg_id=self.tg_id))
        self.builder.button(text='📨 Приглашения и заявки', callback_data=RecruitCall(action='menu', tg_id=self.tg_id))
        self.builder.button(text='🔎 Найти организацию', callback_data=OrganBackCall(where=OrganBackValues.search, tg_id=self.tg_id))
        self.builder.button(text='📜 Все организации', callback_data=OrganBackCall(where=OrganBackValues.list, tg_id=self.tg_id))
        self.builder.button(text='🏆 Топ организаций', callback_data=OrganBackCall(where=OrganBackValues.top, tg_id=self.tg_id))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
    
    def top(self, organs: list[OrganInfo]):
        for n, organ in enumerate(organs, start=1):
            emoji = '' if organ.custom_emodzi_id else f'{organ.emodzi or '🏛'} '
            self.builder.button(text=f'{n}. {emoji}{self.ogr_name(organ.name)} ({organ.member_counts} участ.)', icon_custom_emoji_id=organ.custom_emodzi_id, callback_data=OrganInfoCall(organ_id=organ.id, tg_id=self.tg_id))
        self.builder.row(InlineKeyboardButton(text='↩️ В меню', callback_data=OrganBackCall(where=OrganBackValues.menu, tg_id=self.tg_id).pack()))
        return self.builder.adjust(1).as_markup()

    def give(self, purpose_tg_id: int, is_back: bool = False):
        self.builder.button(text='✅ Да', callback_data=OrganGiveCall(accert=True, purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        if is_back:
            self.builder.button(text='❌ Нет', callback_data=OrganMemberCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        else:
            self.builder.button(text='❌ Нет', callback_data=OrganGiveCall(cancel=True, purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        return self.builder.adjust(2).as_markup()

    def my_organ(self):
        self.builder.button(text='➕ Создать', callback_data=OrganCreateCall(tg_id=self.tg_id))
        self.builder.button(text='🔍 Найти', callback_data=OrganSearchCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ В меню', callback_data=OrganBackCall(where=OrganBackValues.menu, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def create(self, organ_id: int):
        self.builder.button(text='🃏 Моя организация', callback_data=OrganInfoCall(organ_id=organ_id, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()


    def feature_button(
        self, text: str, action: OrganFeatureAction, object_id: int = 0, page: int = 0, event_filter: int = 0,
    ) -> None:
        self.builder.button(
            text=text,
            callback_data=OrganFeatureCall(
                tg_id=self.tg_id, action=action, object_id=object_id, page=page, event_filter=event_filter,
            ),
        )

    def feature_menu_back(self, where: str = 'organ') -> None:
        self.builder.button(text='↩️ В меню', callback_data=MenuCall(tg_id=self.tg_id, where=where))

    def feature_organ_back(self, organ_id: int) -> None:
        self.builder.button(
            text='↩️ К организации',
            callback_data=OrganInfoCall(tg_id=self.tg_id, organ_id=organ_id),
        )

    def feature_private(self, entry: OrganFeatureDeep | None) -> None:
        self.builder.button(text='Открыть в личке', url=(entry or MenuDeep()).url())

    def quest(self, organ_id: int):
        self.feature_button('🏆 Рейтинг', 'quest_ranking', organ_id)
        self.feature_organ_back(organ_id)
        return self.builder.adjust(1).as_markup()

    def quest_ranking(self, data: AnswerOrganQuestRanking | None, organ_id: int, weeks_ago: int, max_weeks_ago: int):
        if weeks_ago < max_weeks_ago:
            self.feature_button('⬅️ Предыдущая неделя', 'quest_ranking', organ_id, 0, weeks_ago + 1)
        if weeks_ago > 0:
            self.feature_button('➡️ Следующая неделя', 'quest_ranking', organ_id, 0, weeks_ago - 1)
        self.feature_button('↩️ К квесту', 'quest', organ_id)
        return self.builder.as_markup()

    def chronicle(self, data: AnswerOrganChronicle, event_filter: int, *, show_restore: bool = False):
        organ_id, page = data.organ_id, data.page
        if page.number > 0:
            self.feature_button('⬅️', 'chronicle', organ_id, page.number - 1, event_filter)
        if page.number + 1 < page.max:
            self.feature_button('➡️', 'chronicle', organ_id, page.number + 1, event_filter)
        self.builder.adjust(2)
        self.builder.row(
            InlineKeyboardButton(
                text='🔎 Фильтр по событию',
                callback_data=OrganFeatureCall(
                    tg_id=self.tg_id, action='event_filter', object_id=organ_id,
                ).pack(),
            )
        )
        if show_restore:
            self.builder.row(InlineKeyboardButton(
                text='📥 Импортировать летопись',
                callback_data=OrganFeatureCall(
                    tg_id=self.tg_id, action='chron_restore', object_id=organ_id,
                ).pack(),
            ))
        self.builder.row(InlineKeyboardButton(
            text='↩️ К организации',
            callback_data=OrganInfoCall(tg_id=self.tg_id, organ_id=organ_id).pack(),
        ))
        return self.builder.as_markup()

    def cancel_announcement(self) -> None:
        self.feature_button('❌ Отмена', 'announcements')
