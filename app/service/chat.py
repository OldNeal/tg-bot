from app.service.setting_list import SettingListMixin
from app.validate.setting_list import is_list_setting
from app.tg.callback.setting_list import ChatListCall
import json5
from aiogram.enums import ChatType, ChatMemberStatus
from app.exception.base import PermissionError, JSONEnterError
from app.service.base import BaseService, AnswerBody
from app.logic.chat import ChatLogic
from app.tg.buttons.chat import ChatIKB
from app.tg.text.chat import ChatText
from app.tg.fsm.state import ChatState
from app.tg.fsm.utils import ChatFSM
from app.tg.settings import coerce_setting_input, is_setting_available, selected_setting_group, values_by_tag


class ChatService(SettingListMixin, BaseService):
    list_callback = ChatListCall
    list_state = ChatState.setting_list_input.state

    async def list_data(self, entity_id):
        await self.check_access()
        return await self.logic.chat_settings()

    async def list_save(self, entity_id, values, tag):
        return await self.logic.chat_settings_redact({tag: values[tag]})

    async def list_back(self, entity_id):
        return await self.get_chat_settings(is_json=False)
    logic_class = ChatLogic
    text_class = ChatText
    ikb_class = ChatIKB
    fsm_class = ChatFSM

    async def chat_info(self, show_settings: bool = True):
        if self.chat.type == ChatType.PRIVATE:
            return await self.answer([AnswerBody(text=self.text.private_chat_unavailable())])
        data = await self.logic.chat_info()
        await self.fsm.set_state()
        return await self.answer([AnswerBody(
            text=self.text.card(data),
            data=data,
            reply_markup=self.IKB.card(
                chat_id=data.chat_id,
                show_settings=show_settings and self.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP),
            ),
        )])

    async def delete_chat(self, chat_id: int, confirmed: bool | None = None):
        if self.chat.type != ChatType.PRIVATE:
            member = await self.bot.get_chat_member(self.chat.id, self.tg_id)
            if member.status not in (ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR):
                raise PermissionError()
        if confirmed is False:
            return await self.chat_info()
        data = await self.logic.saved_chat_info()
        if data.chat_id != chat_id:
            raise PermissionError()
        if confirmed is None:
            return await self.answer([AnswerBody(
                text=self.text.delete_confirm(data),
                reply_markup=self.IKB.confirm_delete(chat_id),
            )])
        await self.logic.delete_chat(chat_id)
        await self.fsm.clear_this_state()
        await self.fsm.set_state()
        return await self.answer([AnswerBody(
            text=self.text.deleted(), reply_markup=self.IKB.deleted(),
            edit_message=True,
        )])

    async def check_access(self):
        if self.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
            raise PermissionError()
        member = await self.bot.get_chat_member(self.chat.id, self.tg_id)
        if member.status in (ChatMemberStatus.LEFT, ChatMemberStatus.KICKED) or (
            member.status == ChatMemberStatus.RESTRICTED and not member.is_member
        ):
            raise PermissionError()

        chat = await self.logic.get_chat_info()
        role = chat.settings.redact_setting
        if role == 'member':
            return
        if role == 'admin' and member.status in (ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR):
            return
        if chat.owner_id is None:
            is_owner = member.status == ChatMemberStatus.CREATOR
        else:
            is_owner = self.user_id == chat.owner_id
        if not is_owner:
            raise PermissionError()

    async def get_chat_settings(self, is_json: bool | None = None, group_tag: str | None = None):
        await self.check_access()
        await self.fsm.set_state()
        await self.fsm.remove_value('chat_setting_tag')
        if is_json is None:
            is_json = await self.fsm.get_value('chat_settings_json', False)
        await self.fsm.update_data(chat_settings_json=is_json)
        if is_json:
            data = await self.logic.chat_settings()
            values = values_by_tag(data.settings.groups)
            return await self.answer([
                AnswerBody(
                    text=self.text.json(values, is_rich=await self.use_rich_message()),
                    data=data,
                    reply_markup=self.IKB.chat_settings_json(),
                    is_rich_text=await self.use_rich_message(),
                )
            ])
        data = await self.logic.chat_settings()
        if group_tag is None:
            group_tag = await self.fsm.get_value('chat_settings_group')
        selected = selected_setting_group(data.settings.groups, group_tag)
        group_tag = selected.tag if selected else None
        await self.fsm.update_data(chat_settings_group=group_tag)
        return await self.answer([
            AnswerBody(
                text=self.text.chat_settings_editor(data.settings.groups, group_tag),
                data=data,
                reply_markup=self.IKB.chat_settings_editor(data.settings.groups, group_tag),
            )
        ])

    async def show_saved_chat_settings(self, is_json: bool | None = None, group_tag: str | None = None):
        try:
            return await self.get_chat_settings(is_json=is_json, group_tag=group_tag)
        except PermissionError:
            return await self.chat_info(show_settings=False)

    async def default_chat_settings_group(self, group_tag: str):
        await self.check_access()
        await self.logic.chat_settings_default(group=group_tag, is_all=False)
        await self.callback.answer('⚙️ Настройки группы сброшены')
        return await self.show_saved_chat_settings(is_json=False, group_tag=group_tag)

    async def default_chat_settings(self, tag: str | None = None, is_all: bool = False):
        await self.check_access()
        await self.logic.chat_settings_default(parametr=tag, is_all=is_all)
        await self.callback.answer('⚙️ Настройка сброшена' if tag else '⚙️ Настройки сброшены')
        return await self.show_saved_chat_settings()

    async def edit_chat_setting(self, tag: str):
        await self.check_access()
        data = await self.logic.chat_settings()
        values = values_by_tag(data.settings.groups)
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag and is_setting_available(parameter, values)
        ), None)
        if parameter is None or not parameter.is_redact or parameter.is_hidden:
            return await self.get_chat_settings(is_json=False)

        if is_list_setting(parameter):
            return await self.list_screen(tag, 0)

        if isinstance(parameter.value, bool):
            await self.logic.chat_settings_redact({tag: not parameter.value})
        elif getattr(parameter, 'choises', None):
            choices = parameter.choises
            options = list(choices) if isinstance(choices, dict) else list(choices)
            if not options:
                return await self.get_chat_settings(is_json=False)
            current_index = options.index(parameter.value) if parameter.value in options else -1
            await self.logic.chat_settings_redact({tag: options[(current_index + 1) % len(options)]})
        elif getattr(parameter, 'allowed_values', None):
            options = list(parameter.allowed_values)
            current_index = options.index(parameter.value) if parameter.value in options else -1
            await self.logic.chat_settings_redact({tag: options[(current_index + 1) % len(options)]})
        else:
            await self.fsm.set_state(ChatState.setting_text)
            await self.fsm.update_data(chat_setting_tag=tag)
            await self.fsm.save_message(self.message.chat.id, self.message.message_id)
            prompt = f'✒️ Введите новое значение для «{self.text.html(parameter.name).escape()}»'
            return await self.answer([AnswerBody(
                text=prompt,
                reply_markup=self.IKB.chat_settings_text_prompt(tag, not parameter.is_default_value),
            )])
        return await self.show_saved_chat_settings(is_json=False)

    async def redact_chat_setting_text(self):
        await self.check_access()
        tag = await self.fsm.get_value('chat_setting_tag')
        if not tag:
            await self.fsm.set_state()
            return await self.get_chat_settings(is_json=False)
        data = await self.logic.chat_settings()
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag
        ), None)
        if (parameter is None or parameter.is_hidden or not parameter.is_redact
                or not is_setting_available(parameter, values_by_tag(data.settings.groups))):
            await self.fsm.set_state()
            return await self.get_chat_settings(is_json=False)
        try:
            value = coerce_setting_input(self.message.text or '', parameter)
        except ValueError as error:
            await self.answer([AnswerBody(
                text=f'⚠️ {error}',
                reply_markup=self.IKB.chat_settings_text_prompt(tag, not parameter.is_default_value),
            )])
            return False
        await self.logic.chat_settings_redact({tag: value})
        saved_message = await self.fsm.get_message()
        result = await self.show_saved_chat_settings(is_json=False)
        if all(saved_message):
            await self.bot.delete_message(*saved_message)
        await self.fsm.remove_value('chat_setting_tag')
        await self.fsm.remove_message()
        return result

    async def to_redact_chat_settings(self):
        await self.check_access()
        await self.fsm.set_state(ChatState.settings)
        await self.fsm.update_data(chat_settings_json=True)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([AnswerBody(
            text='✒️ Отправьте новые настройки в формате JSON',
            reply_markup=self.IKB.chat_settings_json(),
        )])

    async def redact_chat_settings(self):
        await self.check_access()
        try:
            values = json5.loads(self.message.text)
            if not isinstance(values, dict):
                raise TypeError('Ожидается JSON-объект')
            settings = await self.logic.chat_settings()
            current_values = values_by_tag(settings.settings.groups)
            new_values = current_values | values
            parameters = {
                parameter.tag: parameter
                for group in settings.settings.groups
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
                await self.answer([AnswerBody(
                    text=f'⚠️ Нельзя изменить настройки, пока не выполнены их зависимости: {names}. Проверьте зависимые параметры и отправьте JSON ещё раз.',
                    reply_markup=self.IKB.chat_settings_json(),
                )])
                return False
            changes = {
                tag: value for tag, value in values.items()
                if tag not in current_values or current_values[tag] != value
            }
            if changes:
                await self.logic.chat_settings_redact(changes)
        except (ValueError, TypeError) as error:
            raise JSONEnterError('Ввел невалидный json', json=self.message.text) from error
        return await self.show_saved_chat_settings()
