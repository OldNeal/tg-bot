from app.service.setting_list import SettingListMixin
from app.service.warehouse import WarehouseMixin
from app.validate.setting_list import is_list_setting
from app.tg.callback.setting_list import OrganListCall
import json, json5
from secrets import randbelow
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.types import Message

from app.core import schemas

from app.service.base import BaseService, AnswerBody
from app.logic.organ import OrganLogic
from app.tg.text import organ as organ_text
from app.tg.text.organ import OrganText
from app.tg.buttons.organ import OrganIKB
from app.tg.fsm.state import OrganState, OrganFeaturesState
from app.tg.fsm.utils import OrganFSM, OrganFeaturesFSM
from app.tg.callback.back_values import OrganBackValues
from app.tg.callback.organ import (
    OrganChronicleEventCall,
    OrganFeatureCall,
    OrganBackCall,
    OrganQuestWarehouseCall,
    OrganSettingCall,
)
from aiogram.types import InlineKeyboardButton
from app.tg.deep.base import OrganFeatureDeep
from app.exception.organ import OrganPermissioError
from app.exception.base import CoreError, JSONEnterError
from app.tg.settings import coerce_setting_input, is_setting_available, selected_setting_group, values_by_tag

PAGE_SIZE = 8
EVENT_TYPES = tuple(organ_text.EVENTS)
QUEST_HISTORY_START = date(2027, 1, 4)


class OrganService(WarehouseMixin, SettingListMixin, BaseService):
    list_callback = OrganListCall
    list_state = OrganState.setting_list_input.state

    async def list_data(self, entity_id):
        return await self.logic.settings_detail()

    async def list_save(self, entity_id, values, tag):
        return await self.logic.settings_redact(values)

    async def list_back(self, entity_id):
        return await self.get_settings(is_json=False)
    logic_class: type[OrganLogic] = OrganLogic
    logic: OrganLogic
    text_class: type[OrganText] = OrganText
    text: type[OrganText]
    ikb_class: type[OrganIKB] = OrganIKB
    IKB: OrganIKB
    fsm_class: type[OrganFSM] = OrganFSM
    fsm: OrganFSM

    async def menu(self):
        await self.fsm.set_state()
        await self.fsm.remove_value('back_where2')
        return await self.answer([
            AnswerBody(
                text=self.text.menu(),
                reply_markup=self.IKB.menu(),
            )
        ])

    async def my_organ(self):
        try:
            data = await self.logic.info(purpose_tg_id=self.tg_id)
        except CoreError as error:
            if error.code != 458:
                raise
            return await self.answer([
                AnswerBody(
                    text=self.text.my_organ(),
                    reply_markup=self.IKB.my_organ()
                )
            ])
        return await self.show_organ_info(data, OrganBackValues.menu)

    async def member(self, purpose_tg_id: int | None = None, *, user_id: int | None = None, from_info: bool = False, from_members: bool = False, back_callback=None):
        await self.fsm.set_state()
        if user_id is None and purpose_tg_id is None:
            purpose_tg_id = self.purpose.id
        data = await self.logic.member(purpose_tg_id, user_id=user_id)
        return await self.answer([
            AnswerBody(
                text=self.text.member(data),
                data=data,
                reply_markup=self.IKB.member(data, from_info=from_info, from_members=from_members, back_callback=back_callback),
            )
        ])

    async def info(self, organ_id: int | None = None, purpose_tg_id: int | None = None, is_back: bool = False, *, back_callback=None):
        back_where2 = await self.fsm.pop_value('back_where2')
        organ_id = organ_id if not organ_id is None else await self.fsm.get_value('organ_id')
        data = await self.logic.info(organ_id=organ_id,purpose_tg_id=purpose_tg_id)
        return await self.show_organ_info(data, back_where2 or OrganBackValues.menu, back_callback=back_callback)

    async def show_organ_info(self, data: schemas.AnswerOrganInfo, where: str, *, back_callback=None):
        if not back_callback and where:
            back_callback = OrganBackCall(where=where, tg_id=self.tg_id)
        if back_callback and not isinstance(back_callback, str):
            back_callback = back_callback.pack()
        card_ref = await self.fsm.remember_navigation(card_back=back_callback) if back_callback else None
        buff_ref = await self.fsm.remember_navigation(organ_id=data.organ.id, card_ref=card_ref)
        return await self.answer([
            AnswerBody(
                text=self.text(data).info,
                data=data,
                reply_markup=self.IKB.info(data, where=where, back_callback=back_callback, card_ref=card_ref, buff_ref=buff_ref),
            )
        ])

    async def delete_organ(self, organ_id: int, confirmed: bool = False):
        if not confirmed:
            data = await self.logic.info(organ_id=organ_id)
            return await self.answer([AnswerBody(
                text=f'❓ Удалить организацию «{data.organ.name}»? Это действие нельзя отменить.',
                data=data,
                reply_markup=self.IKB.confirm_delete(organ_id),
            )])
        await self.logic.delete(organ_id)
        await self.fsm.remove_value('organ_id')
        return await self.menu()

    async def search(self, value: str | None = None, is_new_search: bool = False, page: int | None = None, *, where: str = OrganBackValues.search):
        page = page if page is not None else await self.fsm.get_value('page', 0)
        if value is None:
            value = await self.fsm.get_value('search_value')
        if value and not is_new_search:
            data = await self.logic.search(value=value, page=page)
        else:
            return await self.to_enter_search()
        max_page = data.page.max
        page = data.page.number
        if len(data.organs) == 0:
            await self.fsm.remove_value('search_value')
            await self.fsm.update_data(back_where2=OrganBackValues.search, page=page)
        else:
            await self.fsm.update_data(
                search_value=data.search_value,
                back_where2=OrganBackValues.search,
                page=page,
            )
        context_ref = await self.fsm.remember_navigation(value=data.search_value or value, where=where)
        return await self.answer([
            AnswerBody(text=self.text.search(data.search_value, data.count, page, max_page),
                data=data,
                reply_markup=self.IKB.organs(data.organs, page, max_page, where, context_ref=context_ref),
            )
        ])

    async def to_enter_search(self):
        await self.fsm.set_state(OrganState.search)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.to_search(),
                reply_markup=self.IKB.back_menu(),
            )
        ])

    async def to_search(self):
        return await self.search(self.message.text, page=0)

    async def enter_search(self):
        await self.fsm.remove_value('search_value')
        return await self.search()

    async def info_members(self, organ_id: int | None = None, page: int | None = None, *, context_ref: str | None = None, card_ref: str | None = None):
        if context_ref is not None:
            context = await self.fsm.recall_navigation(context_ref)
            if context is None or 'organ_id' not in context:
                return await self.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
            organ_id = context['organ_id']
            card_ref = context.get('card_ref')
        page = page if page is not None else await self.fsm.get_value('info_members_page', 0)
        data = await self.logic.info_members(organ_id=organ_id, page=page)
        max_page = data.page.max
        page = data.page.number
        await self.fsm.update_data(organ_id=data.id, info_members_page=page)
        context_ref = await self.fsm.remember_navigation(organ_id=data.id, card_ref=card_ref)
        return await self.answer([
            AnswerBody(
                text=self.text(data).members(page, max_page),
                data=data,
                reply_markup=self.IKB.members(data.members, page, max_page, data.id, context_ref=context_ref, card_ref=card_ref),
            )
        ])

    async def info_description(self, organ_id: int, *, card_ref: str | None = None):
        data = await self.logic.info_description(organ_id=organ_id)
        await self.fsm.update_data(organ_id=data.id)
        return await self.answer([
            AnswerBody(
                text=self.text(data).desc,
                data=data,
                reply_markup=self.IKB.organ_back(data.id, card_ref=card_ref),
            )
        ])

    async def list_context_page(self, page: int, context_ref: str):
        context = await self.fsm.recall_navigation(context_ref)
        if context is None or 'where' not in context:
            return await self.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
        if context['where'] is None:
            return await self.list(page)
        return await self.search(value=context['value'], page=page, where=context['where'])

    async def list(self, page: int | None = None):
        page = page if page is not None else await self.fsm.get_value('page', 0)
        data = await self.logic.list(page=page)
        max_page = data.page.max
        page = data.page.number
        await self.fsm.update_data(back_where2=OrganBackValues.list, page=page)
        context_ref = await self.fsm.remember_navigation(value=None, where=None)
        return await self.answer([
            AnswerBody(
                text=self.text.list(page, max_page),
                data=data,
                reply_markup=self.IKB.organs(data.organs, page, max_page, context_ref=context_ref),
            )
        ])

    async def top(self):
        data = await self.logic.top_members()
        await self.fsm.update_data(back_where2=OrganBackValues.top)
        return await self.answer([
            AnswerBody(
                text=self.text.top(),
                data=data,
                reply_markup=self.IKB.top(data.organs),
            )
        ])

    async def login(self, organ_id: int | None = None, name: str | None = None):
        if organ_id:
            data = await self.logic.login(organ_id=organ_id)
            return await self.answer([
                AnswerBody(
                    text=self.text(data).login,
                    data=data,
                    reply_markup=self.IKB.organ_back(data.organ.id)
                )
            ])
        if name:
            data = await self.logic.search(value=name, page=0)
            page = data.page.number
            max_page = data.page.max
            await self.fsm.update_data(search_value=data.search_value or name, page=page)
            context_ref = await self.fsm.remember_navigation(value=data.search_value or name, where='login')
            return await self.answer([
                AnswerBody(
                    text=self.text.search(data.search_value or name, data.count, page, max_page),
                    data=data,
                    reply_markup=self.IKB.organs(data.organs, page, max_page, 'login', context_ref=context_ref),
                )
            ])
        return await self.search()

    async def to_exit(self):
        data = await self.logic.info()
        return await self.answer([
            AnswerBody(
                text=self.text.to_exit(),
                data=data,
                reply_markup=self.IKB.exit(data.organ.id),
            )
        ])

    async def exit(self):
        data = await self.logic.exit()
        return await self.answer([
            AnswerBody(
                text=self.text(data).exit,
                data=data,
                reply_markup=self.IKB.organ_back(data.organ.id),
            )
        ])

    async def cancel_exit(self):
        data = await self.logic.info()
        return await self.answer([
            AnswerBody(
                text=self.text(data).cancel_exit,
                data=data,
            )
        ])

    async def create(self, name: str):
        if name:
            data = await self.logic.create(name=name)
            return await self.answer([
                AnswerBody(
                    text=self.text(data).create,
                    data=data,
                    reply_markup=self.IKB.create(data.organ.id)
                )
            ])
        return await self.to_enter_name_for_create()

    async def to_enter_name_for_create(self):
        try:
            await self.logic.info()
        except Exception:
            await self.fsm.set_state(OrganState.create)
            await self.fsm.save_message(self.message.chat.id, self.message.message_id)
            return await self.answer([
                AnswerBody(
                    text=self.text.to_create(),
                    reply_markup=self.IKB.cancel()
                )
            ])
        raise OrganPermissioError()

    async def enter_name_for_create(self):
        return await self.create(self.message.text)

    async def get_settings(self, is_json: bool | None = None, group_tag: str | None = None):
        await self.fsm.set_state()
        await self.fsm.remove_value('setting_tag')
        if is_json is None:
            is_json = await self.fsm.get_value('organ_settings_json', False)
        await self.fsm.update_data(organ_settings_json=is_json)
        data = await self.logic.settings_detail()
        values = {
            parameter.tag: parameter.value
            for group in data.settings.groups
            for parameter in group.parametrs
        }
        if is_json:
            return await self.answer([
                AnswerBody(
                    text=self.text(data).settings_values(values),
                    data=data,
                    reply_markup=self.IKB.settings_json(self.is_bot_message),
                    is_rich_text=data.user.setting.use_rich_message,
                )
            ])
        if group_tag is None:
            group_tag = await self.fsm.get_value('organ_settings_group')
        selected = selected_setting_group(data.settings.groups, group_tag)
        group_tag = selected.tag if selected else None
        await self.fsm.update_data(organ_settings_group=group_tag)
        return await self.answer([
            AnswerBody(
                text=self.text.settings_editor(data.settings.groups, group_tag),
                data=data,
                reply_markup=self.IKB.settings_values(self.is_bot_message, data.settings.groups, group_tag)
            )
        ])

    async def setting_subparameters(self, tag: str):
        data = await self.logic.settings_detail()
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag and parameter.subparameters
        ), None)
        if parameter is None:
            return await self.get_settings()
        return await self.answer([
            AnswerBody(
                text=self.text(data).settings_subparameters(parameter),
                data=data,
                reply_markup=self.IKB.settings_subparameters(parameter)
            )
        ])

    async def edit_setting_subparameter(self, tag: str, subtag: str | None = None):
        if subtag is None:
            return await self.setting_subparameters(tag)
        data = await self.logic.settings_detail()
        setting_values = values_by_tag(data.settings.groups)
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag and is_setting_available(parameter, setting_values)
        ), None)
        subparameter = next((
            subparameter for subparameter in (parameter.subparameters or [])
            if subparameter.tag == subtag and subparameter.is_redact and not subparameter.is_hidden
        ), None) if parameter else None
        if parameter is None or subparameter is None:
            return await self.get_settings()

        current = parameter.value.get(subtag, subparameter.default_value)
        if subparameter.type_ == 'bool' and isinstance(current, bool):
            await self.save_setting_subparameter(tag, subtag, not current)
            return await self.setting_subparameters(tag)

        await self.fsm.set_state(OrganState.setting_subparameter)
        await self.fsm.update_data(setting_tag=tag, setting_subtag=subtag)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([AnswerBody(
            text=f'✒️ Введите новое значение для «{subparameter.name}»',
            reply_markup=self.IKB.settings_subparameter_prompt(
                tag,
                subtag,
                has_default=not subparameter.is_default_value,
            ),
        )])

    async def save_setting_subparameter(self, tag: str, subtag: str, value):
        data = await self.logic.settings()
        values = data.values
        parent_value = dict(values.get(tag) or {})
        parent_value[subtag] = value
        values[tag] = parent_value
        await self.logic.settings_redact(values)

    async def redact_setting_subparameter(self):
        tag = await self.fsm.get_value('setting_tag')
        subtag = await self.fsm.get_value('setting_subtag')
        if not tag or subtag is None:
            await self.fsm.set_state()
            return await self.get_settings()
        data = await self.logic.settings_detail()
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag
        ), None)
        subparameter = next((
            subparameter for subparameter in (parameter.subparameters or [])
            if subparameter.tag == subtag
        ), None) if parameter else None
        if subparameter is None:
            await self.fsm.set_state()
            return await self.get_settings(is_json=False)
        try:
            value = coerce_setting_input(self.message.text or '', subparameter)
        except ValueError as error:
            return await self.answer([AnswerBody(
                text=f'⚠️ {error}',
                reply_markup=self.IKB.settings_subparameter_prompt(
                    tag,
                    subtag,
                has_default=not subparameter.is_default_value,
                ),
            )])
        await self.save_setting_subparameter(tag, subtag, value)
        msg0 = await self.fsm.get_message()
        await self.fsm.set_state()
        if all(msg0):
            await self.bot.delete_message(*msg0)
        await self.fsm.remove_value('setting_tag')
        await self.fsm.remove_value('setting_subtag')
        await self.fsm.remove_message()
        return await self.setting_subparameters(tag)

    async def default_settings_group(self, group_tag: str):
        await self.logic.settings_default(group=group_tag, is_all=False)
        await self.callback.answer('⚙️ Настройки группы сброшены')
        return await self.get_settings(is_json=False, group_tag=group_tag)

    async def default_settings(
        self,
        tag: str | None = None,
        subtag: str | None = None,
        is_all: bool = False,
    ):
        if subtag is not None and tag is not None:
            detail = await self.logic.settings_detail()
            parent = next((
                parameter
                for group in detail.settings.groups
                for parameter in group.parametrs
                if parameter.tag == tag
            ), None)
            subparameter = next((
                subparameter for subparameter in (parent.subparameters or [])
                if subparameter.tag == subtag
            ), None) if parent else None
            if subparameter is None:
                return await self.get_settings(is_json=False)
            await self.save_setting_subparameter(tag, subtag, getattr(subparameter, 'default_value', None))
            await self.fsm.set_state()
            await self.fsm.remove_value('setting_tag')
            await self.fsm.remove_value('setting_subtag')
            await self.fsm.remove_message()
            await self.callback.answer('⚙️ Параметр сброшен')
            return await self.setting_subparameters(tag)

        if tag is not None and not is_all:
            detail = await self.logic.settings_detail()
            values = values_by_tag(detail.settings.groups)
            parameter = next((
                parameter
                for group in detail.settings.groups
                for parameter in group.parametrs
                if parameter.tag == tag
            ), None)
            if parameter is None:
                return await self.get_settings(is_json=False)
            values[tag] = getattr(parameter, 'default_value', None)
            await self.logic.settings_redact(values)
        else:
            await self.logic.settings_default(parametr=tag, is_all=is_all)
        await self.callback.answer('⚙️ Настройка сброшена' if tag else '⚙️ Настройки сброшены')
        return await self.get_settings()

    async def edit_setting(self, tag: str):
        data = await self.logic.settings_detail()
        values = values_by_tag(data.settings.groups)
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag and is_setting_available(parameter, values)
        ), None)
        if parameter is None or parameter.is_hidden or not parameter.is_redact:
            return await self.get_settings(is_json=False)
        if tag == 'quest_warehouse_id':
            return await self.quest_warehouse()
        if parameter.subparameters:
            return await self.setting_subparameters(tag)
        if is_list_setting(parameter):
            return await self.list_screen(tag, 0)

        if isinstance(parameter.value, bool):
            values[tag] = not parameter.value
            await self.logic.settings_redact(values)
            return await self.get_settings(is_json=False)
        choices = getattr(parameter, 'choises', None)
        options = list(choices) if isinstance(choices, dict) else list(parameter.allowed_values or [])
        if options:
            current_index = options.index(parameter.value) if parameter.value in options else -1
            values[tag] = options[(current_index + 1) % len(options)]
            await self.logic.settings_redact(values)
            return await self.get_settings(is_json=False)

        await self.fsm.set_state(OrganState.setting_text)
        await self.fsm.update_data(setting_tag=tag)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([AnswerBody(
            text=f'✒️ Введите новое значение для «{parameter.name}»',
            reply_markup=self.IKB.settings_text_prompt(tag, not parameter.is_default_value),
        )])

    async def quest_warehouse(self, page: int = 0, warehouse_id: int | None = None):
        data = await self.logic.settings_detail()
        parameter = next((p for group in data.settings.groups for p in group.parametrs
                          if p.tag == 'quest_warehouse_id' and p.is_redact and not p.is_hidden), None)
        if parameter is None:
            return await self.get_settings(is_json=False)
        warehouses = list(await self.logic.warehouses())
        if warehouse_id is not None:
            if warehouse_id and not any(w.id == warehouse_id for w in warehouses):
                raise CoreError('Склад недоступен. Откройте список заново.')
            await self.logic.settings_redact({'quest_warehouse_id': warehouse_id or None})
            return await self.get_settings(is_json=False, group_tag=parameter.group)
        total = max(1, (len(warehouses) + 7) // 8)
        page = min(max(page, 0), total - 1)
        for warehouse in warehouses[page * 8:(page + 1) * 8]:
            marker = '✅ ' if parameter.value == warehouse.id else ''
            call = OrganQuestWarehouseCall(tg_id=self.tg_id, warehouse_id=warehouse.id, select=True)
            self.IKB.builder.row(InlineKeyboardButton(
                text=f'{marker}📦 {warehouse.name} · №{warehouse.id}'[:64], callback_data=call.pack(),
            ))
        navigation = []
        for label, number in [('⬅️', page - 1), ('➡️', page + 1)]:
            if 0 <= number < total:
                call = OrganQuestWarehouseCall(tg_id=self.tg_id, page=number)
                navigation.append(InlineKeyboardButton(text=label, callback_data=call.pack()))
        if navigation:
            self.IKB.builder.row(*navigation)
        default = OrganQuestWarehouseCall(tg_id=self.tg_id, select=True)
        self.IKB.builder.row(InlineKeyboardButton(
            text=f'{"✅ " if parameter.value is None else ""}⚙️ По умолчанию', callback_data=default.pack(),
        ))
        self.IKB.builder.row(InlineKeyboardButton(
            text='↩️ К настройкам', callback_data=OrganSettingCall(tg_id=self.tg_id).pack(),
        ))
        text = '📦 Выберите склад для наград за квесты' if warehouses else '📦 Доступных складов пока нет'
        return await self.answer([AnswerBody(text=text, reply_markup=self.IKB.builder.as_markup())])

    async def redact_setting_text(self):
        tag = await self.fsm.get_value('setting_tag')
        if not tag:
            await self.fsm.set_state()
            return await self.get_settings(is_json=False)
        data = await self.logic.settings_detail()
        values = values_by_tag(data.settings.groups)
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag
        ), None)
        if parameter is None:
            await self.fsm.set_state()
            return await self.get_settings(is_json=False)
        try:
            value = coerce_setting_input(self.message.text or '', parameter)
        except ValueError as error:
            return await self.answer([AnswerBody(
                text=f'⚠️ {error}',
                reply_markup=self.IKB.settings_text_prompt(tag, not parameter.is_default_value),
            )])
        values[tag] = value
        await self.logic.settings_redact(values)
        msg0 = await self.fsm.get_message()
        await self.fsm.set_state()
        if all(msg0):
            await self.bot.delete_message(*msg0)
        await self.fsm.remove_value('setting_tag')
        await self.fsm.remove_message()
        return await self.get_settings(is_json=False)

    async def to_redact_settings(self):
        await self.fsm.set_state(OrganState.settings)
        await self.fsm.update_data(organ_settings_json=True)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.to_enter_paramet(),
                reply_markup=self.IKB.settings_json(self.is_bot_message),
            )
        ])

    async def redact_settings(self):
        try:
            values = json5.loads(self.message.text)
            if not isinstance(values, dict):
                raise TypeError('Ожидается JSON-объект')
            data = await self.logic.settings_detail()
            current_values = values_by_tag(data.settings.groups)
            new_values = current_values | values
            parameters = {
                parameter.tag: parameter
                for group in data.settings.groups
                for parameter in group.parametrs
            }
            unavailable = [
                parameters[tag].name
                for tag, value in values.items()
                if tag in parameters
                and value != current_values.get(tag)
                and not is_setting_available(parameters[tag], new_values)
            ]
            if unavailable:
                names = ', '.join(unavailable)
                return await self.answer([AnswerBody(
                    text=f'⚠️ Нельзя изменить настройки, пока не выполнены их зависимости: {names}. Проверьте зависимые параметры и отправьте JSON ещё раз.',
                    reply_markup=self.IKB.settings_json(self.is_bot_message),
                )])
            await self.logic.settings_redact(new_values)
        except (json.JSONDecodeError, TypeError) as error:
            raise JSONEnterError(
                'Ввел невалидный json',
                json=self.message.text,
            ) from error
        msg0 = await self.fsm.get_message()
        await self.fsm.set_state()
        await self.bot.delete_message(*msg0)
        await self.fsm.remove_message()
        return await self.get_settings()

    async def capture(self):
        data = await self.logic.capture()
        return await self.answer([
            AnswerBody(
                text=self.text(data).capture,
                data=data,
                reply_markup=(self.IKB.organ_back(data.organ.id) if self.is_bot_message else None),
            )
        ])

    async def uprank( self, purpose_tg_id: int, rank: int | None = None):
        data = await self.logic.uprank(purpose_tg_id=purpose_tg_id, rank=rank)
        return await self.answer([
            AnswerBody(
                text=self.text(data).uprank(data.new_rank),
                data=data,
                reply_markup=(self.IKB.member_back(purpose_tg_id) if self.is_bot_message else None),
            )
        ])

    async def downrank( self, purpose_tg_id: int, rank: int | None = None):
        data = await self.logic.downrank(purpose_tg_id=purpose_tg_id, rank=rank)
        return await self.answer([
            AnswerBody(
                text=self.text(data).downrank(data.new_rank),
                data=data,
                reply_markup=(self.IKB.member_back(purpose_tg_id) if self.is_bot_message else None),
            )
        ])

    async def kick(self, purpose_tg_id: int | None = None):
        target_tg_id = purpose_tg_id if purpose_tg_id is not None else self.purpose.id
        data = await self.logic.member(purpose_tg_id=target_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.kick(data),
                data=data,
                reply_markup=self.IKB.kick(data, self.is_bot_message),
            )
        ])

    async def accert_kick(self, purpose_tg_id: int):
        data = await self.logic.kick(purpose_tg_id=purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text(data).accert_kick,
                data=data,
                reply_markup=self.IKB.back(OrganBackValues.members),
            )
        ])

    async def cancel_kick(self):
        data = await self.logic.member()
        return await self.answer([
            AnswerBody(
                text=self.text(data).cancel_kick,
                data=data,
            )
        ])

    async def titul(
        self,
        purpose_tg_id: int,
        titul: str | None = None
    ):
        target_tg_id = purpose_tg_id if purpose_tg_id is not None else self.purpose.id
        member = await self.logic.member(user_id=self.user_id)
        if not member.for_buttons.is_redact_titul:
            raise OrganPermissioError()
        if not titul:
            return await self.to_titul_redact(target_tg_id)
        return await self.titul_redact(titul=titul, purpose_tg_id=purpose_tg_id)

    async def to_titul_redact(self, purpose_tg_id: int | None = None):
        target_tg_id = await self.fsm.get_value('purpose_tg_id', purpose_tg_id if purpose_tg_id is not None else self.tg_id)
        await self.fsm.set_state(OrganState.titul)
        await self.fsm.update_data(purpose_tg_id=target_tg_id)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.redact_titul(),
                reply_markup=self.IKB.redact_titul(target_tg_id, self.is_bot_message),
            )
        ])

    async def titul_redact(self, titul: str | None = None, purpose_tg_id: int | None = None):
        target_tg_id = await self.fsm.get_value('purpose_tg_id', purpose_tg_id if purpose_tg_id is not None else self.tg_id)
        data = await self.logic.titul_redact(target_tg_id, titul or self.message.text)
        await self.fsm.remove_value('purpose_tg_id')
        return await self.answer([
            AnswerBody(
                text=self.text(data).titul(data.old_titul, data.new_titul),
                data=data,
                reply_markup=self.IKB.member_back(target_tg_id),
            )
        ])

    async def titul_delete(self, purpose_tg_id: int | None = None):
        target_tg_id = purpose_tg_id if purpose_tg_id is not None else self.purpose.id
        data = await self.logic.titul_delete(purpose_tg_id=target_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text(data).titul(data.old_titul, data.new_titul),
                data=data,
                reply_markup=self.IKB.member_back(target_tg_id),
            )
        ])

    async def to_give(self, purpose_tg_id: int | None = None):
        target_tg_id = purpose_tg_id if purpose_tg_id is not None else self.purpose.id
        data = await self.logic.member(purpose_tg_id=target_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.to_give(data),
                data=data,
                reply_markup=self.IKB.give(target_tg_id, self.is_bot_message),
            )
        ])

    async def give(self, purpose_tg_id: int):
        data = await self.logic.give(purpose_tg_id=purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.give(data),
                data=data,
                reply_markup=self.IKB.member_back(purpose_tg_id),
            )
        ])

    async def cancel_give(self):
        data = await self.logic.info()
        return await self.answer([
            AnswerBody(
                text=self.text(data).cancel_give,
                data=data,
            )
        ])

    @property
    def feature_fsm(self) -> OrganFeaturesFSM:
        return OrganFeaturesFSM(self.state)

    async def screen(self, text: str, *, edit_message: bool | None = None, columns: int = 1):
        return await self.answer([AnswerBody(
            text=text, reply_markup=self.IKB.builder.adjust(columns).as_markup(), edit_message=edit_message,
        )])

    async def require_private(self, entry: OrganFeatureDeep | None = None):
        if self.chat.type == ChatType.PRIVATE:
            return []
        self.IKB.feature_private(entry)
        return await self.screen('Этот раздел открывается в личном чате с ботом.', edit_message=False)

    async def clear_input(self):
        if await self.feature_fsm.get_state() in (OrganFeaturesState.input.state, OrganFeaturesState.confirm.state):
            await self.feature_fsm.clear_this_state()
            await self.feature_fsm.set_state()

    async def can_restore_chronicle(self, organ_id: int) -> bool:
        permissions = await self.logic.button_permissions()
        return permissions.is_give and permissions.organ_id == organ_id

    async def quest(self, call: OrganFeatureCall):
        data = await self.logic.quest()
        if data.organ_id != call.object_id:
            raise CoreError('Организация изменилась. Откройте карточку заново.')
        return await self.answer([AnswerBody(
            text=self.text.quest(data), reply_markup=self.IKB.quest(data.organ_id),
        )])

    async def quest_ranking(self, call: OrganFeatureCall):
        permissions = await self.logic.button_permissions()
        if not permissions.is_member or permissions.organ_id != call.object_id:
            raise CoreError('Организация изменилась. Откройте карточку заново.')
        today = datetime.now(ZoneInfo('Europe/Moscow')).date()
        week_start = today - timedelta(days=today.weekday())
        max_weeks_ago = min(5200, max(0, (week_start - QUEST_HISTORY_START).days // 7))
        weeks_ago = min(call.event_filter, max_weeks_ago)
        data = await self.logic.quest_ranking(weeks_ago, 0)
        return await self.answer([AnswerBody(
            text=self.text.quest_ranking(data),
            reply_markup=self.IKB.quest_ranking(data, call.object_id, weeks_ago, max_weeks_ago),
        )])

    async def chronicle(self, call: OrganFeatureCall, *, show_restore: bool = True):
        event_type = EVENT_TYPES[call.event_filter - 1] if 0 < call.event_filter <= len(EVENT_TYPES) else None
        data = await self.logic.chronicle(
            organ_id=call.object_id or None, page=call.page,
            per_page=PAGE_SIZE, event_type=event_type,
        )
        return await self.answer([AnswerBody(
            text=self.text.chronicle(data, event_type),
            reply_markup=self.IKB.chronicle(
                data, call.event_filter,
                show_restore=show_restore and await self.can_restore_chronicle(data.organ_id),
            ),
        )])

    async def restore_chronicle(self, call: OrganFeatureCall):
        if not await self.can_restore_chronicle(call.object_id):
            raise OrganPermissioError()
        try:
            result = await self.logic.restore_chronicle()
        except CoreError as error:
            if error.code != 409:
                raise
            await self.callback.answer('Летопись уже импортирована.')
        else:
            await self.callback.answer(f'Импортировано записей: {result.restored}')
        return await self.chronicle(call, show_restore=False)

    async def chronicle_filter(self, organ_id: int):
        self.IKB.feature_button('📋 Все события', 'chronicle', organ_id)
        for index, title in enumerate(organ_text.EVENTS.values(), start=1):
            self.IKB.feature_button(title, 'chronicle', organ_id, event_filter=index)
        return await self.screen('Выберите тип события.', columns=2)

    async def chronicle_event(self, call: OrganChronicleEventCall):
        event = await self.logic.chronicle_event(
            event_id=int(call.event_ref, 16), organ_id=call.organ_id,
        )
        self.IKB.feature_button('↩️ В летопись', 'chronicle', event.organ_id, call.page, call.event_filter)
        return await self.screen(organ_text.chronicle_event(event))

    async def announcements(self):
        permissions = await self.logic.button_permissions()
        if permissions.is_send_announcement:
            self.IKB.feature_button('✍️ Написать объявление', 'announce')
        if permissions.organ_id:
            self.IKB.feature_organ_back(permissions.organ_id)
        else:
            self.IKB.feature_menu_back()
        text = 'Объявление получат участники вашей организации, кроме вас.'
        if not permissions.is_send_announcement:
            text = 'У вас нет права отправлять объявления.'
        return await self.screen(f'<b>📣 Объявления</b>\n{text}')

    async def prompt_announcement(self):
        permissions = await self.logic.button_permissions()
        if not permissions.is_member:
            raise CoreError('Вы не участник организации.')
        if not (await self.logic.announcement_access()).can_send:
            raise CoreError('У вас нет права отправлять объявления.')
        self.IKB.cancel_announcement()
        [prompt] = await self.screen(organ_text.ANNOUNCEMENT_PROMPT)
        await self.feature_fsm.update_data(action='announce', organ_id=permissions.organ_id)
        await self.feature_fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.feature_fsm.set_state(OrganFeaturesState.input)
        return [prompt]

    async def delete_feature_prompt(self, previous: tuple[int | None, int | None], current: Message):
        chat_id, message_id = previous
        if chat_id is None or message_id is None or previous == (current.chat.id, current.message_id):
            return
        try:
            await self.bot.delete_message(chat_id, message_id)
        except TelegramAPIError as error:
            self.botlog.logger.debug('Не удалось удалить подсказку организации', error=str(error))

    async def replace_feature_prompt(self, text: str):
        previous = await self.feature_fsm.get_message()
        [prompt] = await self.screen(text)
        await self.feature_fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.delete_feature_prompt(previous, prompt)
        return [prompt]

    async def finish_feature_input(self, text: str):
        previous = await self.feature_fsm.get_message()
        await self.clear_input()
        [answer] = await self.screen(text)
        await self.delete_feature_prompt(previous, answer)
        return [answer]

    async def check_input_organization(self):
        permissions = await self.logic.button_permissions()
        if not permissions.is_member or permissions.organ_id != await self.feature_fsm.get_value('organ_id'):
            await self.clear_input()
            raise CoreError('Организация изменилась. Откройте раздел и начните заново.')

    async def confirm_announcement(self, token: int):
        if (
            await self.feature_fsm.get_state() != OrganFeaturesState.confirm.state
            or await self.feature_fsm.get_value('token') != token
        ):
            raise CoreError('Подтверждение устарело. Откройте раздел объявлений.')
        await self.check_input_organization()
        text = await self.feature_fsm.pop_value('announcement')
        if not text:
            raise CoreError('Объявление уже отправляется.')
        try:
            result = await self.logic.announcement_send(text)
        except CoreError:
            await self.feature_fsm.update_data(announcement=text)
            raise
        self.IKB.feature_button('↩️ К объявлениям', 'announcements')
        return await self.finish_feature_input(
            f'✅ Объявление поставлено в очередь. Получателей: {result.queued_recipients}.'
        )

    async def enter(self, raw: str):
        if await self.feature_fsm.get_value('action') == 'warehouse':
            return await self.warehouse_input(raw)
        if await self.feature_fsm.get_value('action') != 'announce':
            await self.clear_input()
            raise CoreError('Откройте раздел и начните заново.')
        await self.check_input_organization()
        text = raw.strip()
        if not 1 <= len(text) <= 700:
            self.IKB.cancel_announcement()
            return await self.screen(organ_text.ANNOUNCEMENT_PROMPT)
        token = randbelow(2_147_483_647)
        self.IKB.feature_button('📣 Отправить участникам', 'announce_send', token)
        self.IKB.cancel_announcement()
        messages = await self.replace_feature_prompt(organ_text.announcement_preview(text))
        await self.feature_fsm.update_data(announcement=text, token=token)
        await self.feature_fsm.set_state(OrganFeaturesState.confirm)
        return messages
