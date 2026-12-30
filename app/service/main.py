from app.service.setting_list import SettingListMixin
from app.validate.setting_list import is_list_setting
from app.tg.callback.setting_list import UserListCall
from app.tg.callback.main import MainInfoPhotoCall, MainInfoTextCall
from aiogram.enums import ChatType
from aiogram.types import BufferedInputFile, InputMediaPhoto, InputRichMessage, InputRichBlockPhoto

from aiogram.filters import CommandObject
import json5
import asyncio
from time import perf_counter

from aiogram.exceptions import TelegramAPIError, TelegramBadRequest

from app.card import CardRenderError, render_info
from app.exception.base import PermissionError
from app.service.base import BaseService, AnswerBody
from app.logic.main import MainLogic
from app.tg.text.main import MainText
from app.tg.text.utils import TextHTML
from app.tg.buttons.main import MainIKB
from app.tg.fsm.state import MainState
from app.tg.fsm.utils import MainFSM
from app.validate.core import AnswerUsersBody
from app.exception.base import JSONEnterError
from app.tg.settings import coerce_setting_input, is_setting_available, selected_setting_group, values_by_tag
from app.tg.user_search import parse_user_search

class MainService(SettingListMixin, BaseService):
    list_has_achievements = True
    list_callback = UserListCall
    list_state = MainState.setting_list_input.state

    async def list_data(self, entity_id):
        return await self.logic.user_settings()

    async def list_save(self, entity_id, values, tag):
        return await self.logic.user_settings_redact({tag: values[tag]})

    async def list_back(self, entity_id):
        return await self.get_user_settings(is_json=False)
    logic_class: type[MainLogic] = MainLogic
    logic: MainLogic
    text_class: type[MainText] = MainText
    text: type[MainText]
    ikb_class: type[MainIKB] = MainIKB
    IKB: MainIKB
    fsm_class: type[MainFSM] = MainFSM
    fsm: MainFSM

    async def start(self):
        await self.fsm.set_state()
        return await self.answer([
            AnswerBody(text=self.text.start(), reply_markup=self.IKB.start())
        ])

    async def menu(self):
        return await self.answer([
            AnswerBody(
                text=self.text.menu(),
                reply_markup=self.IKB.menu(
                    show_chat=self.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP),
                ),
            )
        ])

    async def disable_notifications(self):
        await self.logic.user_settings_redact({'get_notify': False})

    async def info(self, purpose_tg_id: int | None = None, *, user_id: int | None = None, from_member: bool = False, back_callback=None):
        data = await self.logic.info(purpose_tg_id=purpose_tg_id, user_id=user_id)
        target = data.purpose or data.user
        can_invite = False
        if target.user_id != self.user_id and data.member is None:
            can_invite = (await self.logic.button_permissions()).is_invite
        return await self.answer([
            AnswerBody(
                text=self.text(data).info_with_achievements(),
                data=data,
                reply_markup=self.IKB.info(
                    data, from_member=from_member, back_callback=back_callback,
                    is_admin=self.is_admin, can_invite=can_invite,
                )
            )
        ])

    async def info_photo(self, user_id: int):
        profile = await self.logic.info(user_id=user_id)
        try:
            png = await render_info(profile, bot=self.bot)
        except CardRenderError:
            self.botlog.logger.exception('Не удалось создать фото-карточку', tg_id=self.tg_id)
            return await self.callback.answer('Не удалось создать фото-карточку. Попробуйте ещё раз.', show_alert=True)

        photo = InputMediaPhoto(media=BufferedInputFile(png, filename='profile.png'))
        try:
            await self.bot.edit_message_text(
                chat_id=self.chat.id,
                message_id=self.message.message_id,
                rich_message=InputRichMessage(blocks=[InputRichBlockPhoto(photo=photo)]),
                parse_mode=None,
                reply_markup=self.info_toggle_keyboard(to_photo=False, user_id=user_id),
            )
        except TelegramAPIError:
            self.botlog.logger.exception('Не удалось показать фото-карточку', tg_id=self.tg_id)
            return await self.callback.answer('Не удалось показать фото-карточку. Попробуйте ещё раз.', show_alert=True)
        await self.callback.answer()

    def info_toggle_keyboard(self, *, to_photo: bool, user_id: int):
        markup = self.message.reply_markup
        rows = [list(row) for row in markup.inline_keyboard]
        previous = MainInfoTextCall if to_photo else MainInfoPhotoCall
        callback = MainInfoPhotoCall if to_photo else MainInfoTextCall
        old_data = previous(tg_id=self.tg_id, user_id=user_id).pack()
        for row in rows:
            for index, button in enumerate(row):
                if button.callback_data == old_data:
                    row[index] = button.model_copy(update={
                        'text': '🖼 Фото-карточка' if to_photo else '📄 Текстовая карточка',
                        'callback_data': callback(tg_id=self.tg_id, user_id=user_id).pack(),
                    })
        return markup.model_copy(update={'inline_keyboard': rows})

    async def info_text(self, user_id: int):
        profile = await self.logic.info(user_id=user_id)
        return await self.answer([AnswerBody(
            text=self.text(profile).info_with_achievements(),
            data=profile,
            reply_markup=self.info_toggle_keyboard(to_photo=True, user_id=user_id),
        )])

    async def ping(self):
        async def telegram_ping():
            start = perf_counter()
            try:
                await asyncio.wait_for(self.bot.get_me(), timeout=5)
            except (TelegramAPIError, asyncio.TimeoutError, OSError):
                return None
            return int((perf_counter() - start) * 1000)

        async def core_ping():
            try:
                return await asyncio.wait_for(self.logic.test_core_connect(), timeout=5)
            except asyncio.TimeoutError:
                return None

        core_latency, tg_ping, (postgres_ping, redis_ping) = await asyncio.gather(
            core_ping(), telegram_ping(), self.logic.database_pings(),
        )
        return await self.answer([
            AnswerBody(text=self.text.check_ping(core_latency, tg_ping, postgres_ping, redis_ping), is_rich_text=await self.use_rich_message())
        ])

    async def my_state(self):
        data = await self.fsm.get_data()
        return await self.answer([
            AnswerBody(
                text=self.text.json(data, is_rich=await self.use_rich_message()),
                data=None,
                reply_markup=self.IKB.my_state(),
                is_rich_text=await self.use_rich_message(),
            )
        ])

    async def my_state_clear(self):
        data = await self.fsm.clear()
        return await self.answer([
            AnswerBody(
                text=self.text.state_clear(),
                data=None,
                is_rich_text=await self.use_rich_message(),
            )
        ])

    async def my_state_pop(self, command: CommandObject):
        data = await self.fsm.get_data()
        key = command.args
        if key in data:
            data.pop(key)
            await self.fsm.set_data(data)
            text = self.text.state_pop()
        else:
            text = self.text.state_dont_pop()
        return await self.answer([
            AnswerBody(text=text, data=None, is_rich_text=await self.use_rich_message())
        ])

    async def users(self, page: int | None = None, notice: str | None = None):
        await self.fsm.set_state()
        await self.fsm.remove_value('search')
        data = await self.logic.users_list(page=page or 0)
        return await self.show_users(data, notice=notice)

    async def users_search_fields(self):
        await self.fsm.set_state()
        return await self.answer([
            AnswerBody(
                text=self.text.users_search_fields(),
                reply_markup=self.IKB.users_search_fields(),
            )
        ])

    async def to_users_search(self, field: str):
        if field not in self.IKB.search_fields:
            return await self.users_search_fields()
        text = self.text.users_search_input(field)
        result = await self.answer([
            AnswerBody(
                text=text,
                reply_markup=self.IKB.back_to_list(),
            )
        ])
        prompt = result[0]
        await self.fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.fsm.update_data(search_field=field)
        await self.fsm.set_state(MainState.users_search)
        return result

    async def search_users(self):
        field = await self.fsm.get_value('search_field')
        if field not in self.IKB.search_fields:
            await self.fsm.set_state()
            return await self.users_search_fields()

        criteria = parse_user_search(field, self.message.text)
        data = await self.logic.users_search(page=0, **criteria)
        await self.fsm.update_data(search=criteria, page=data.page.number)
        saved_message = await self.fsm.get_message()
        result = await self.show_users(data, is_search=True)
        await self.fsm.set_state()
        await self.fsm.remove_message()
        if saved_message[0] is not None and saved_message[1] is not None:
            try:
                await self.bot.delete_message(*saved_message)
            except TelegramBadRequest as error:
                if 'message to delete not found' not in error.message.lower():
                    raise
        return result

    async def users_page(self, page: int, *, context_ref: str | None = None):
        if context_ref is None:
            criteria = await self.fsm.get_value('search')
        else:
            context = await self.fsm.recall_navigation(context_ref)
            if context is None:
                return await self.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
            criteria = context['criteria']
            await self.fsm.update_data(search=criteria)
        if criteria:
            data = await self.logic.users_search(page=page, **criteria)
            return await self.show_users(data, is_search=True)
        data = await self.logic.users_list(page=page)
        return await self.show_users(data)

    async def show_users(
        self,
        data: AnswerUsersBody,
        is_search: bool = False,
        notice: str | None = None,
    ):
        current_page = data.users
        max_page = data.page.max
        page = data.page.number
        count = data.count
        await self.fsm.update_data(page=page)
        criteria = await self.fsm.get_value('search') if is_search else None
        context_ref = await self.fsm.remember_navigation(criteria=criteria)
        if is_search:
            text = self.text.users_search_results(count, page, max_page)
        else:
            text = self.text.users_list(count, page, max_page)
        if notice:
            text = f'{notice}{TextHTML.separator(n=2)}{text}'
        return await self.answer([
            AnswerBody(
                text=text,
                data=data,
                reply_markup=self.IKB.users(current_page, page, max_page, context_ref=context_ref),
            )
        ])

    async def confirm_user_delete(self, user_id: int):
        data = await self.logic.user_info(user_id=user_id)
        return await self.answer([
            AnswerBody(
                text=self.text.user_delete_confirm(data.purpose),
                data=data,
                reply_markup=self.IKB.confirm_user_delete(user_id),
            )
        ])

    async def user_info(self, user_id: int | None = None, *, show_discord: bool = False):
        await self.fsm.set_state()
        data = await self.logic.user_info(user_id if not user_id is None else self.user_id)
        discord = data.purpose.discord
        show_discord = discord is not None and (show_discord or data.purpose.telegram is None)
        return await self.answer([
            AnswerBody(
                text=self.text.user_info(data.purpose, show_discord=show_discord),
                data=data,
                reply_markup=self.IKB.user_info(data, show_discord=show_discord),
            )
        ])

    async def unlink_discord(self, discord_id: int, *, confirmed: bool):
        data = await self.logic.user_info(self.user_id)
        user = data.purpose
        if (
            user is None or user.telegram is None or user.telegram.tg_id != self.tg_id
            or user.discord is None or user.discord.ds_id != discord_id
        ):
            await self.callback.answer('❌ Привязка Discord уже изменилась', show_alert=True)
            return await self.user_info(show_discord=True)

        if confirmed:
            await self.logic.unlink_discord()
            await self.callback.answer('✅ Discord-аккаунт отвязан')
            return await self.user_info()

        await self.callback.answer()
        return await self.answer([
            AnswerBody(
                text=self.text.discord_unlink_confirm(user),
                data=data,
                reply_markup=self.IKB.confirm_discord_unlink(user.user_id, discord_id),
            )
        ])

    USER_SETTING_CHOICES = {
        'notify_platform': {'auto': 'Все подключённые платформы', 'telegram': 'Telegram', 'discord': 'Discord', 'both': 'Telegram и Discord'},
        'notify_type': {
            'ephemeral_message': 'Сообщение только для вас',
            'private_chat': 'В личный чат с ботом',
        },
    }

    async def get_user_settings(self, is_json: bool | None = None, group_tag: str | None = None):
        await self.fsm.set_state()
        await self.fsm.remove_value('user_setting_tag')
        if is_json is None:
            is_json = await self.fsm.get_value('user_settings_json', False)
        await self.fsm.update_data(user_settings_json=is_json)
        if is_json:
            data = await self.logic.user_settings()
            values = values_by_tag(data.settings.groups)
            return await self.answer([
                AnswerBody(
                    text=self.text.json(values, is_rich=data.user.setting.use_rich_message),
                    data=data,
                    reply_markup=self.IKB.user_settings_json(),
                    is_rich_text=data.user.setting.use_rich_message,
                )
            ])
        data = await self.logic.user_settings()
        if group_tag is None:
            group_tag = await self.fsm.get_value('user_settings_group')
        selected = selected_setting_group(data.settings.groups, group_tag)
        group_tag = selected.tag if selected else None
        await self.fsm.update_data(user_settings_group=group_tag)
        return await self.answer([
            AnswerBody(
                text=self.text.user_settings_editor(data.settings.groups, group_tag),
                data=data,
                reply_markup=self.IKB.user_settings_editor(
                    data.settings.groups, group_tag, discord_linked=data.user.discord is not None,
                ),
            )
        ])

    async def default_user_settings_group(self, group_tag: str):
        await self.logic.user_settings_default(group=group_tag, is_all=False)
        await self.callback.answer('⚙️ Настройки группы сброшены')
        return await self.get_user_settings(is_json=False, group_tag=group_tag)

    async def default_user_settings(self, tag: str | None = None, is_all: bool = False):
        if tag and not is_all:
            data = await self.logic.user_settings()
            parameter = next((
                parameter
                for group in data.settings.groups
                for parameter in group.parametrs
                if parameter.tag == tag
            ), None)
            if parameter is None:
                return await self.get_user_settings(is_json=False)
            await self.logic.user_settings_redact({tag: parameter.default_value})
        else:
            await self.logic.user_settings_default(parametr=tag, is_all=is_all)
        await self.callback.answer('⚙️ Настройка сброшена' if tag else '⚙️ Настройки сброшены')
        return await self.get_user_settings()

    async def edit_user_setting(self, tag: str):
        data = await self.logic.user_settings()
        values = values_by_tag(data.settings.groups)
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag and is_setting_available(parameter, values)
        ), None)
        if parameter is None or not parameter.is_redact or parameter.is_hidden:
            return await self.get_user_settings(is_json=False)

        if is_list_setting(parameter):
            return await self.list_screen(tag, 0)

        if isinstance(parameter.value, bool):
            values[tag] = not parameter.value
            await self.logic.user_settings_redact({tag: values[tag]})
        elif getattr(parameter, 'choises', None) or tag in self.USER_SETTING_CHOICES:
            choices = getattr(parameter, 'choises', None) or self.USER_SETTING_CHOICES[tag]
            options = list(choices) if isinstance(choices, dict) else list(choices)
            if not options:
                return await self.get_user_settings(is_json=False)
            current_index = options.index(parameter.value) if parameter.value in options else -1
            values[tag] = options[(current_index + 1) % len(options)]
            await self.logic.user_settings_redact({tag: values[tag]})
        elif getattr(parameter, 'allowed_values', None):
            options = list(parameter.allowed_values)
            current_index = options.index(parameter.value) if parameter.value in options else -1
            values[tag] = options[(current_index + 1) % len(options)]
            await self.logic.user_settings_redact({tag: values[tag]})
        else:
            await self.fsm.set_state(MainState.setting_text)
            await self.fsm.update_data(user_setting_tag=tag)
            await self.fsm.save_message(self.message.chat.id, self.message.message_id)
            prompt = f'✒️ Введите новое значение для «{parameter.name}»'
            return await self.answer([AnswerBody(
                text=prompt,
                reply_markup=self.IKB.user_settings_text_prompt(tag, not parameter.is_default_value),
            )])
        return await self.get_user_settings(is_json=False)

    async def redact_user_setting_text(self):
        tag = await self.fsm.get_value('user_setting_tag')
        if not tag:
            await self.fsm.set_state()
            return await self.get_user_settings(is_json=False)
        data = await self.logic.user_settings()
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag
        ), None)
        if parameter is None:
            await self.fsm.set_state()
            return await self.get_user_settings(is_json=False)
        try:
            value = coerce_setting_input(self.message.text or '', parameter)
        except ValueError as error:
            await self.answer([AnswerBody(
                text=f'⚠️ {error}',
                reply_markup=self.IKB.user_settings_text_prompt(tag, not parameter.is_default_value),
            )])
            return False
        await self.logic.user_settings_redact({tag: value})
        saved_message = await self.fsm.get_message()
        await self.fsm.set_state()
        if all(saved_message):
            await self.bot.delete_message(*saved_message)
        await self.fsm.remove_value('user_setting_tag')
        await self.fsm.remove_message()
        return await self.get_user_settings(is_json=False)

    async def to_redact_user_settings(self):
        await self.fsm.set_state(MainState.settings)
        await self.fsm.update_data(user_settings_json=True)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([AnswerBody(
            text='✒️ Отправьте новые настройки в формате JSON',
            reply_markup=self.IKB.user_settings_json(),
        )])

    async def redact_user_settings(self):
        try:
            values = json5.loads(self.message.text)
            if not isinstance(values, dict):
                raise TypeError('Ожидается JSON-объект')
            settings = await self.logic.user_settings()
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
                    reply_markup=self.IKB.user_settings_json(),
                )])
                return False
            await self.logic.user_settings_redact(new_values)
        except (ValueError, TypeError) as error:
            raise JSONEnterError('Ввел невалидный json', json=self.message.text) from error
        return await self.get_user_settings()

    async def update_user(self):
        await self.logic.update_user()
        await self.store.user.update_user(self.tg_id)
        return await self.answer([
            AnswerBody(text=self.text.user_updated())
        ])

    async def delete_user(self, user_id: int | None = None, confirmed: bool = False):
        my_user_id = self.user_id
        if user_id is None:
            user_id = my_user_id
        if user_id != my_user_id and not self.is_admin:
            raise PermissionError()
        if not confirmed:
            return await self.user_info(user_id)

        user = await self.logic.user_delete(user_id)
        criteria = await self.fsm.get_value('search')
        data = (
            await self.logic.users_search(**criteria)
            if criteria else await self.logic.users_list()
        )

        return await self.answer([
            AnswerBody(
                text=self.text.user_deleted(user),
                data=data,
                reply_markup=self.IKB.back('main'),
            )
        ])
