from aiogram.exceptions import TelegramBadRequest
from types import SimpleNamespace

from app.service.base import AnswerBody
from app.tg.buttons.setting_list import SettingListIKB
from app.tg.settings import coerce_setting_input, is_setting_available, values_by_tag
from app.tg.text.setting_list import SettingListText
from app.validate.setting_list import ACHIEVEMENT_CALLBACK_TAG, ACHIEVEMENT_LIST_TAG, is_list_setting, list_maximum, revision, setting_tag_token


class SettingListMixin:
    def list_uses_achievements(self, parameter):
        return self.list_has_achievements and parameter.tag == ACHIEVEMENT_LIST_TAG

    list_has_achievements = False

    async def list_parameter(self, tag, entity_id):
        data = await self.list_data(entity_id)
        values = values_by_tag(data.settings.groups)
        parameter = next((p for group in data.settings.groups for p in group.parametrs
                          if p.tag == tag and p.is_redact and not p.is_hidden
                          and is_setting_available(p, values) and is_list_setting(p)), None)
        if parameter is None or not isinstance(parameter.value, list):
            return data, values, None
        return data, values, parameter

    def list_keyboard(self, parameter, entity_id, *, prompt=False, labels=None):
        return SettingListIKB(self.tg_id, self.list_callback).list_editor(
            parameter, entity_id, showcase=self.list_uses_achievements(parameter), prompt=prompt, labels=labels,
        )

    async def list_screen(self, tag, entity_id=0):
        data, values, parameter = await self.list_parameter(tag, entity_id)
        if parameter is None:
            return await self.list_back(entity_id)
        labels = await self.logic.earned_achievement_choices() if self.list_uses_achievements(parameter) else None
        result = await self.answer([AnswerBody(
            text=SettingListText.screen(parameter, showcase=self.list_uses_achievements(parameter)),
            data=data, reply_markup=self.list_keyboard(parameter, entity_id, labels=labels),
        )])
        await self.fsm.set_state()
        return result

    async def achievement_picker(self, parameter, entity_id, options, page):
        return await self.answer([AnswerBody(
            text=SettingListText.picker(bool(options)),
            reply_markup=SettingListIKB(self.tg_id, self.list_callback).achievement_picker(
                parameter, entity_id, options, page,
            ),
        )])

    async def list_action(self, call):
        if self.list_has_achievements and call.tag == ACHIEVEMENT_CALLBACK_TAG:
            call = call.model_copy(update={"tag": ACHIEVEMENT_LIST_TAG})
        if call.action == "back":
            return await self.list_back(call.entity_id)
        if call.tag.startswith('~h'):
            data = await self.list_data(call.entity_id)
            tags = [p.tag for group in data.settings.groups for p in group.parametrs]
            # Previously sent buttons contain the full tag; preserve them.
            matches = [call.tag] if call.tag in tags else [tag for tag in tags if setting_tag_token(tag) == call.tag]
            if len(matches) != 1:
                await self.callback.answer(SettingListText.list_changed, show_alert=True)
                return await self.list_back(call.entity_id)
            call = call.model_copy(update={'tag': matches[0]})
        data, values, parameter = await self.list_parameter(call.tag, call.entity_id)
        if parameter is None:
            return await self.list_back(call.entity_id)
        if call.action == "show":
            return await self.list_screen(call.tag, call.entity_id)
        maximum = list_maximum(parameter)
        if self.list_uses_achievements(parameter) and call.action in {"add", "pick"}:
            if maximum is not None and len(parameter.value) >= maximum:
                return await self.callback.answer(SettingListText.showcase_full, show_alert=True)
            labels = await self.logic.earned_achievement_choices()
            options = [(code, labels[code]) for code in sorted(labels) if code not in parameter.value]
            if call.action == "add":
                return await self.achievement_picker(parameter, call.entity_id, options, call.index)
            if call.revision != revision([parameter.value, [code for code, _ in options]]) or not 0 <= call.index < len(options):
                await self.callback.answer(SettingListText.showcase_changed, show_alert=True)
                return await self.achievement_picker(parameter, call.entity_id, options, 0)
            values[call.tag] = [*parameter.value, options[call.index][0]]
            await self.list_save(call.entity_id, values, call.tag)
            return await self.list_screen(call.tag, call.entity_id)
        if call.action == "add":
            if maximum is not None and len(parameter.value) >= maximum:
                return await self.callback.answer(SettingListText.limit(maximum), show_alert=True)
            result = await self.answer([AnswerBody(text=SettingListText.prompt(parameter),
                                                  reply_markup=self.list_keyboard(parameter, call.entity_id, prompt=True))])
            await self.fsm.remove_value('list_pending')
            await self.fsm.update_data(list_tag=call.tag, list_entity_id=call.entity_id)
            await self.fsm.save_message(self.message.chat.id, self.message.message_id)
            await self.fsm.set_state(self.list_state)
            return result
        if call.action == "del" or (call.action in {"up", "down"} and self.list_uses_achievements(parameter)):
            if call.revision != revision(parameter.value) or call.index >= len(parameter.value) or call.index < 0:
                await self.callback.answer(SettingListText.list_changed, show_alert=True)
                return await self.list_screen(call.tag, call.entity_id)
            items = parameter.value.copy()
            if call.action == "up":
                if call.index == 0:
                    return await self.list_screen(call.tag, call.entity_id)
                items[call.index - 1], items[call.index] = items[call.index], items[call.index - 1]
            elif call.action == "down":
                if call.index + 1 >= len(items):
                    return await self.list_screen(call.tag, call.entity_id)
                items[call.index], items[call.index + 1] = items[call.index + 1], items[call.index]
            else:
                minimum = parameter.min_items if parameter.min_items is not None else parameter.min_length
                if minimum is not None and len(items) <= minimum:
                    return await self.callback.answer(SettingListText.limit(minimum, minimum=True), show_alert=True)
                items.pop(call.index)
            values[call.tag] = items
            await self.list_save(call.entity_id, values, call.tag)
            return await self.list_screen(call.tag, call.entity_id)

    async def list_input(self):
        tag = await self.fsm.get_value("list_tag")
        entity_id = await self.fsm.get_value("list_entity_id", 0)
        data, values, parameter = await self.list_parameter(tag, entity_id)
        if parameter is None:
            return await self.list_back(entity_id)
        if self.list_uses_achievements(parameter):
            return await self.list_screen(tag, entity_id)
        raw_value = (self.message.text or "").strip()
        try:
            value = coerce_setting_input(raw_value, SimpleNamespace(type_=parameter.item_type or 'str')) if raw_value else None
            input_error = None
        except ValueError as error:
            value = None
            input_error = str(error)
        pending = await self.fsm.get_value('list_pending')
        already_saved = (
            isinstance(pending, dict) and pending.get('tag') == tag
            and pending.get('entity_id') == entity_id and pending.get('value') == value
            and pending.get('items') == parameter.value
        )
        maximum = list_maximum(parameter)
        error = None
        if not raw_value:
            error = SettingListText.empty_value
        elif input_error:
            error = input_error
        elif not already_saved and maximum is not None and len(parameter.value) >= maximum:
            error = SettingListText.limit(maximum)
        elif parameter.allowed_values is not None and value not in parameter.allowed_values:
            error = SettingListText.invalid_value
        if error:
            return await self.answer([AnswerBody(text=SettingListText.input_error(error), reply_markup=self.list_keyboard(parameter, entity_id, prompt=True))])
        if not already_saved:
            values[tag] = [*parameter.value, value]
            await self.fsm.update_data(list_pending={
                'tag': tag, 'entity_id': entity_id, 'value': value, 'items': values[tag],
            })
            await self.list_save(entity_id, values, tag)
        old_message = await self.fsm.get_message()
        result = await self.list_screen(tag, entity_id)
        if all(old_message):
            try:
                await self.bot.delete_message(*old_message)
            except TelegramBadRequest as error:
                if 'message to delete not found' not in error.message.lower():
                    raise
        await self.fsm.remove_message()
        await self.fsm.remove_value('list_pending')
        return result
