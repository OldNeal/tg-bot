from app.service.setting_list import SettingListMixin
from app.validate.setting_list import is_list_setting
from app.tg.callback.setting_list import PaperListCall
import json
import json5
from typing import Literal
from aiogram.enums import ChatMemberStatus, ChatType

from app.logic.news_paper import NewsPaperLogic
from app.exception.base import JSONEnterError
from app.validate.core import AnswerAllNewsPaperInfo, AnswerNewsPaperInfoReaders
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.news_paper import NewsPaperIKB
from app.tg.fsm.state import NewsPaperState
from app.tg.fsm.utils import NewsPaperFSM
from app.tg.text.news_paper import NewsPaperText
from app.tg.settings import coerce_setting_input, is_setting_available, selected_setting_group, values_by_tag

class NewsPaperAction:
    subscribe = 'subscribe'
    unsubscribe = 'unsubscribe'
    notify = 'notify'
    make_editor = 'make_editor'
    fire_editor = 'fire_editor'

    @property
    def literal(self):
        return Literal[NewsPaperAction.subscribe, NewsPaperAction.unsubscribe, NewsPaperAction.notify, NewsPaperAction.make_editor, NewsPaperAction.fire_editor]


class NewsPaperService(SettingListMixin, BaseService):
    list_callback = PaperListCall
    list_state = NewsPaperState.setting_list_input.state

    async def list_data(self, entity_id):
        return await self.logic.settings(entity_id)

    async def list_save(self, entity_id, values, tag):
        return await self.logic.settings_redact(entity_id, values)

    async def list_back(self, entity_id):
        return await self.get_settings(entity_id, is_json=False)
    logic_class: type[NewsPaperLogic] = NewsPaperLogic
    logic: NewsPaperLogic
    text_class: type[NewsPaperText] = NewsPaperText
    text: type[NewsPaperText]
    ikb_class: type[NewsPaperIKB] = NewsPaperIKB
    IKB: NewsPaperIKB
    fsm_class: type[NewsPaperFSM] = NewsPaperFSM
    fsm: NewsPaperFSM

    async def menu(self):
        return await self.answer([
            AnswerBody(
                text=self.text.menu(),
                reply_markup=self.IKB.menu(),
            )
        ])

    async def search(self, value: str | None = None, page: int | None = None, action_mode: str = 'search'):
        value = value or await self.fsm.get_value('search_value')
        if not value:
            return await self.to_enter_search()
        page = page if page is not None else await self.fsm.get_value('page', 0)
        data = await self.logic.search(name=value, page=page)
        return await self._show_news_papers(data, action_mode, page, value)

    async def _show_news_papers(
        self,
        data: AnswerAllNewsPaperInfo,
        mode: Literal['search', 'all', 'list', 'editors', 'subscribe'],
        page: int,
        value: str | None = None,
    ):
        news_papers = data.news_papers
        max_page = data.page.max
        page = data.page.number
        count = data.count
        if mode in {'search', 'subscribe'}:
            search_value = data.search_value or value
            if search_value is None:
                raise ValueError('Не указан поисковый запрос для списка газет')
            text = self.text.search(search_value, count, page, max_page)
            await self.fsm.update_data(
                mode=mode,
                page=page,
                search_value=search_value,
            )
        elif mode == 'all':
            text = self.text.all(count, page, max_page)
            await self.fsm.update_data(mode=mode, page=page)
        elif mode == 'list':
            text = self.text.my_list(count, page, max_page)
            await self.fsm.update_data(mode=mode, page=page)
        else:
            text = self.text.editors(count, page, max_page)
            await self.fsm.update_data(mode=mode, page=page)
        context_ref = await self.fsm.remember_navigation(mode=mode, value=search_value if mode in {'search', 'subscribe'} else None)
        return await self.answer([
            AnswerBody(
                text=text,
                data=data,
                reply_markup=self.IKB.news_papers(
                    news_papers,
                    page,
                    max_page,
                    mode,
                    True, context_ref=context_ref
                ),
            )
        ])

    async def to_enter_search(self):
        await self.fsm.set_state(NewsPaperState.search)
        await self.fsm.save_message(self.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.to_search(),
                reply_markup=self.IKB.back_to_menu(),
            )
        ])

    async def to_search(self):
        await self.fsm.remove_value('search_value')
        return await self.search(value=self.message.text, page=0)

    async def _page_for_mode(
        self,
        mode: Literal['all', 'list', 'editors'],
        page: int | None,
    ):
        if page is not None:
            return page
        if await self.fsm.get_value('mode') == mode:
            return await self.fsm.get_value('page', 0)
        return 0

    async def all(self, page: int | None = None):
        page = await self._page_for_mode('all', page)
        data = await self.logic.all(page=page)
        return await self._show_news_papers(data, 'all', page)
    
    async def list(self, page: int | None = None):
        page = await self._page_for_mode('list', page)
        data = await self.logic.list(page=page)
        return await self._show_news_papers(data, 'list', page)

    async def editors(self, page: int | None = None):
        page = await self._page_for_mode('editors', page)
        data = await self.logic.editors(page=page)
        return await self._show_news_papers(data, 'editors', page)

    async def info(self, news_paper_id: int):
        data = await self.logic.info(news_paper_id)
        mode = await self.fsm.get_value('mode', 'search')
        page = await self.fsm.get_value('page', 0)
        return await self.answer([
            AnswerBody(
                text=self.text.info(data.news_paper),
                data=data,
                reply_markup=self.IKB.news_paper_info(
                    news_paper_id,
                    for_buttons=data.for_buttons,
                    mode=mode,
                    page=page,
                ),
            )
        ])

    async def delete_news_paper(self, news_paper_id: int, confirmed: bool = False):
        if not confirmed:
            data = await self.logic.info(news_paper_id)
            return await self.answer([AnswerBody(
                text=f'❓ Удалить газету «{data.news_paper.name}»? Это действие нельзя отменить.',
                data=data,
                reply_markup=self.IKB.confirm_delete(news_paper_id),
            )])
        await self.logic.delete(news_paper_id)
        await self.fsm.remove_value('news_paper_id')
        return await self.menu()

    async def info_description(self, news_paper_id: int):
        data = await self.logic.info_description(news_paper_id)
        return await self.answer([
            AnswerBody(
                text=self.text.description(data),
                data=data,
                reply_markup=self.IKB.back_to_info(data.id),
            )
        ])

    async def capture(self, news_paper_id: int):
        data = await self.logic.capture(news_paper_id)
        mode = await self.fsm.get_value('mode', 'search')
        page = await self.fsm.get_value('page', 0)
        return await self.answer([
            AnswerBody(
                text=self.text.capture(data.news_paper),
                data=data,
                reply_markup=(
                    self.IKB.news_paper_info(
                        news_paper_id,
                        for_buttons=data.for_buttons,
                        mode=mode,
                        page=page,
                    )
                    if data.for_buttons is not None
                    else None
                ),
            )
        ])

    async def get_settings(self, news_paper_id: int | None = None, is_json: bool | None = None, group_tag: str | None = None):
        if news_paper_id is None:
            news_paper_id = await self.fsm.get_value('news_paper_id')
        if news_paper_id is None:
            raise ValueError('Не указан ID газеты для настроек')

        await self.fsm.set_state()
        await self.fsm.update_data(news_paper_id=news_paper_id)
        if is_json is None:
            is_json = await self.fsm.get_value('news_paper_settings_json', False)
        await self.fsm.update_data(news_paper_settings_json=is_json)
        data = await self.logic.settings(news_paper_id)
        values = values_by_tag(data.settings.groups)
        if is_json:
            return await self.answer([
                AnswerBody(
                    text=self.text.settings_values(values),
                    data=data,
                    reply_markup=self.IKB.settings_json(news_paper_id),
                )
            ])
        if group_tag is None:
            group_tag = await self.fsm.get_value('news_paper_settings_group')
        selected = selected_setting_group(data.settings.groups, group_tag)
        group_tag = selected.tag if selected else None
        await self.fsm.update_data(news_paper_settings_group=group_tag)
        return await self.answer([
            AnswerBody(
                text=self.text.settings_editor(data.settings.groups, group_tag),
                data=data,
                reply_markup=self.IKB.settings_values(news_paper_id, data.settings.groups, group_tag),
            )
        ])

    async def default_settings_group(self, news_paper_id: int, group_tag: str):
        await self.logic.settings_default(news_paper_id, group=group_tag, is_all=False)
        await self.callback.answer('⚙️ Настройки группы сброшены')
        return await self.get_settings(news_paper_id, is_json=False, group_tag=group_tag)

    async def default_settings(
        self,
        news_paper_id: int | None = None,
        tag: str | None = None,
        is_all: bool = True,
    ):
        if news_paper_id is None:
            news_paper_id = await self.fsm.get_value('news_paper_id')
        if news_paper_id is None:
            raise ValueError('Не указан ID газеты для настроек')
        if tag is not None and not is_all:
            data = await self.logic.settings(news_paper_id)
            values = values_by_tag(data.settings.groups)
            parameter = next((
                parameter
                for group in data.settings.groups
                for parameter in group.parametrs
                if parameter.tag == tag
            ), None)
            if parameter is None:
                return await self.get_settings(news_paper_id, is_json=False)
            values[tag] = getattr(parameter, 'default_value', None)
            await self.logic.settings_redact(news_paper_id, values)
        else:
            await self.logic.settings_default(news_paper_id, parametr=tag, is_all=is_all)
        await self.callback.answer('⚙️ Параметр сброшен' if tag else '⚙️ Настройки сброшены')
        return await self.get_settings(news_paper_id)

    async def edit_setting(self, news_paper_id: int, tag: str):
        data = await self.logic.settings(news_paper_id)
        values = values_by_tag(data.settings.groups)
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag and is_setting_available(parameter, values)
        ), None)
        if parameter is None or parameter.is_hidden or not parameter.is_redact:
            return await self.get_settings(news_paper_id, is_json=False)

        if is_list_setting(parameter):
            return await self.list_screen(tag, news_paper_id)

        if isinstance(parameter.value, bool):
            values[tag] = not parameter.value
            await self.logic.settings_redact(news_paper_id, values)
            return await self.get_settings(news_paper_id, is_json=False)

        choices = getattr(parameter, 'choises', None)
        options = list(choices) if isinstance(choices, dict) else list(parameter.allowed_values or [])
        if options:
            current_index = options.index(parameter.value) if parameter.value in options else -1
            values[tag] = options[(current_index + 1) % len(options)]
            await self.logic.settings_redact(news_paper_id, values)
            return await self.get_settings(news_paper_id, is_json=False)

        await self.fsm.update_data(news_paper_id=news_paper_id, news_paper_setting_tag=tag)
        await self.fsm.set_state(NewsPaperState.setting_text)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([AnswerBody(
            text=f'✒️ Введите новое значение для «{parameter.name}»',
            reply_markup=self.IKB.settings_text_prompt(news_paper_id, tag, not parameter.is_default_value),
        )])

    async def redact_setting_text(self):
        news_paper_id = await self.fsm.get_value('news_paper_id')
        tag = await self.fsm.get_value('news_paper_setting_tag')
        if news_paper_id is None or not tag:
            await self.fsm.set_state()
            return await self.get_settings(news_paper_id)
        data = await self.logic.settings(news_paper_id)
        values = values_by_tag(data.settings.groups)
        parameter = next((
            parameter
            for group in data.settings.groups
            for parameter in group.parametrs
            if parameter.tag == tag
        ), None)
        if parameter is None:
            await self.fsm.set_state()
            return await self.get_settings(news_paper_id, is_json=False)
        try:
            value = coerce_setting_input(self.message.text or '', parameter)
        except ValueError as error:
            await self.answer([AnswerBody(
                text=f'⚠️ {error}',
                reply_markup=self.IKB.settings_text_prompt(news_paper_id, tag, not parameter.is_default_value),
            )])
            return False
        values[tag] = value
        await self.logic.settings_redact(news_paper_id, values)
        saved_message = await self.fsm.get_message()
        await self.fsm.set_state()
        if all(saved_message):
            await self.bot.delete_message(*saved_message)
        await self.fsm.remove_value('news_paper_setting_tag')
        await self.fsm.remove_message()
        return await self.get_settings(news_paper_id, is_json=False)

    async def to_redact_settings(self, news_paper_id: int | None = None):
        if news_paper_id is None:
            news_paper_id = await self.fsm.get_value('news_paper_id')
        if news_paper_id is None:
            raise ValueError('Не указан ID газеты для настроек')
        await self.fsm.update_data(news_paper_id=news_paper_id)
        await self.fsm.update_data(news_paper_settings_json=True)
        await self.fsm.set_state(NewsPaperState.settings)
        await self.fsm.save_message(self.message.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.to_enter_settings(),
                reply_markup=self.IKB.settings_json(news_paper_id),
            )
        ])

    async def redact_settings(self):
        news_paper_id = await self.fsm.get_value('news_paper_id')
        if news_paper_id is None:
            raise ValueError('Не указан ID газеты для настроек')
        try:
            parametrs = json5.loads(self.message.text)
            if not isinstance(parametrs, dict):
                raise TypeError('Ожидается JSON-объект')
            data = await self.logic.settings(news_paper_id)
            current_values = values_by_tag(data.settings.groups)
            new_values = current_values | parametrs
            parameters = {
                parameter.tag: parameter
                for group in data.settings.groups
                for parameter in group.parametrs
            }
            unavailable = [
                parameters[tag].name
                for tag, value in parametrs.items()
                if tag in parameters
                and value != current_values.get(tag)
                and not is_setting_available(parameters[tag], new_values)
            ]
            if unavailable:
                names = ', '.join(unavailable)
                await self.answer([AnswerBody(
                    text=f'⚠️ Нельзя изменить настройки, пока не выполнены их зависимости: {names}. Проверьте зависимые параметры и отправьте JSON ещё раз.',
                    reply_markup=self.IKB.settings_json(news_paper_id),
                )])
                return False
        except (json.JSONDecodeError, ValueError, TypeError) as error:
            raise JSONEnterError(
                'Ввел невалидный json',
                json=self.message.text,
            ) from error
        await self.logic.settings_redact(news_paper_id, new_values)
        return await self.get_settings(news_paper_id)

    async def context_page(self, page: int, context_ref: str):
        context = await self.fsm.recall_navigation(context_ref)
        if context is None:
            return await self.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
        mode = context['mode']
        if mode == 'readers':
            return await self.readers(context['news_paper_id'], page)
        if mode == 'all':
            return await self.all(page)
        if mode == 'list':
            return await self.list(page)
        if mode == 'editors':
            return await self.editors(page)
        return await self.search(value=context['value'], page=page, action_mode=mode)

    async def readers(self, news_paper_id: int, page: int | None = None):
        if page is None:
            current_news_paper_id = await self.fsm.get_value('news_paper_id')
            page = (
                await self.fsm.get_value('readers_page', 0)
                if current_news_paper_id == news_paper_id
                else 0
            )
        return await self._show_readers(news_paper_id, page)

    async def select_news_paper(
        self,
        action: NewsPaperAction.literal,
        page: int = 0,
        purpose_tg_id: int | None = None,
    ):
        if purpose_tg_id is not None:
            await self.fsm.update_data(action_purpose_tg_id=purpose_tg_id)
        elif await self.fsm.get_value('action_purpose_tg_id') is None:
            await self.fsm.update_data(action_purpose_tg_id=self.logic.purpose_tg_id)

        if action == NewsPaperAction.subscribe:
            data = await self.logic.for_subscribe(page=page)
        elif action == NewsPaperAction.unsubscribe:
            data = await self.logic.list(page=page)
        else:
            data = await self.logic.editors(page=page)
        max_page = data.page.max
        page = data.page.number
        return await self.answer([
            AnswerBody(
                text=self.text.choose_news_paper(action, data.count, page, max_page),
                data=data,
                reply_markup=self.IKB.news_papers(
                    data.news_papers,
                    page,
                    max_page,
                    action,
                ),
            )
        ])

    async def run_news_paper_action(self, action: NewsPaperAction.literal, news_paper_id: int):
        if action == NewsPaperAction.subscribe:
            return await self.subscribe(news_paper_id)
        if action == NewsPaperAction.unsubscribe:
            return await self.unsubscribe(news_paper_id)
        if action == NewsPaperAction.notify:
                reply_message_id = await self.fsm.pop_value('reply_message_id')
                result = await self.notify(news_paper_id, reply_message_id)
                if reply_message_id:
                    await self.message.delete()
                return result
        purpose_tg_id = await self.fsm.get_value(
            'action_purpose_tg_id',
            self.logic.purpose_tg_id,
        )
        if action == NewsPaperAction.make_editor:
            return await self.make_editor(news_paper_id, purpose_tg_id)
        return await self.fire_editor(news_paper_id, purpose_tg_id)

    async def _show_readers(self, news_paper_id: int, page: int):
        data: AnswerNewsPaperInfoReaders = await self.logic.readers(news_paper_id, page=page)
        max_page = data.page.max
        page = data.page.number
        await self.fsm.update_data(
            news_paper_id=news_paper_id,
            readers_page=page
        )
        context_ref = await self.fsm.remember_navigation(mode='readers', news_paper_id=news_paper_id)
        return await self.answer([
            AnswerBody(
                text=self.text.readers(data.name, page, max_page),
                data=data,
                reply_markup=self.IKB.readers(data.readers, news_paper_id, page, max_page, context_ref=context_ref),
            )
        ])

    async def reader(self, news_paper_id: int, purpose_tg_id: int):
        readers_page = await self.fsm.get_value('readers_page', 0)
        data = await self.logic.reader(news_paper_id, purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.reader(data),
                data=data,
                reply_markup=self.IKB.reader(
                    news_paper_id,
                    readers_page,
                    purpose_tg_id,
                    data.for_buttons,
                ),
            )
        ])

    async def to_give(self, news_paper_id: int, purpose_tg_id: int):
        data = await self.logic.reader(news_paper_id, purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.to_give(data),
                data=data,
                reply_markup=self.IKB.give_news_paper(news_paper_id, purpose_tg_id),
            )
        ])

    async def give(self, news_paper_id: int, purpose_tg_id: int):
        data = await self.logic.give(news_paper_id, purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.give(data),
                data=data,
                reply_markup=self.IKB.back_to_reader(
                    news_paper_id,
                    purpose_tg_id,
                ),
            )
        ])
    
    async def create(self, name: str | None = None):
        if name:
            data = await self.logic.create(name=name)
            return await self.answer([
                AnswerBody(
                    text=self.text.created(data.news_paper),
                    data=data,
                    reply_markup=self.IKB.create(data.news_paper.id)
                )
            ])
        return await self.to_enter_name_for_create()

    async def to_enter_name_for_create(self):
        await self.fsm.set_state(NewsPaperState.create)
        await self.fsm.save_message(self.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text=self.text.to_create(),
                reply_markup=self.IKB.cancel(),
            )
        ])

    async def enter_name_for_create(self):
        return await self.create(self.message.text)

    async def subscribe(self, news_paper_id: int | None = None):
        if news_paper_id is None:
            return await self.select_news_paper('subscribe')
        data = await self.logic.subscribe(news_paper_id)
        return await self.answer([
            AnswerBody(
                text=self.text.sub(self.tg_id, data.news_paper.name),
                reply_markup=self.IKB.back_to_info(data.news_paper.id),
            )
        ])
    
    async def unsubscribe(self, news_paper_id: int | None = None):
        if news_paper_id is None:
            return await self.select_news_paper('unsubscribe')
        data = await self.logic.unsubscribe(news_paper_id)
        return await self.answer([
            AnswerBody(
                text=self.text.unsub(self.tg_id, data.news_paper.name),
                reply_markup=self.IKB.back_to_info(data.news_paper.id),
            )
        ])

    async def to_unsubscribe(self, news_paper_id: int):
        data = await self.logic.info(news_paper_id)
        return await self.answer([
            AnswerBody(
                text=self.text.confirm_unsub(data.news_paper),
                data=data,
                reply_markup=self.IKB.confirm_unsubscribe(news_paper_id),
            )
        ])

    
    async def notify(self, news_paper_id: int | None = None, reply_message_id: int | None = None):
        if self.message.reply_to_message:
            reply_message_id = self.message.reply_to_message.message_id
            await self.fsm.update_data(reply_message_id=reply_message_id)
        if news_paper_id is None:
            return await self.select_news_paper('notify')
        data = await self.logic.notify(news_paper_id)
        eligible_readers = [reader for reader in data.readers if reader.user.telegram]
        if self.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
            members = []
            for reader in eligible_readers:
                member = await self.bot.get_chat_member(self.chat.id, reader.user.telegram.tg_id)
                if member.status in (ChatMemberStatus.LEFT, ChatMemberStatus.KICKED):
                    continue
                if member.status == ChatMemberStatus.RESTRICTED and not member.is_member:
                    continue
                members.append(reader)
            eligible_readers = members
            if not eligible_readers:
                return await self.answer([AnswerBody(
                    text='🔔 Среди читателей газеты нет участников этой группы.',
                    reply_message_id=reply_message_id,
                )])
        return await self.answer([
            AnswerBody(
                text=self.text.notify({
                    reader.user.telegram.tg_id: self.text.answer_user_name(reader.user)
                    for reader in readers
                    if reader.user.telegram
                }),
                reply_message_id=reply_message_id
            ) for readers in self.to_pages(eligible_readers)
        ])
    
    async def to_notify(self, news_paper_id: int):
        return await self.answer([
            AnswerBody(
                text=self.text.to_notify(news_paper_id),
                reply_markup=self.IKB.back_to_info(news_paper_id)
            )
        ])

    async def make_editor(self, news_paper_id: int, purpose_tg_id: int):
        data = await self.logic.make_editor(news_paper_id, purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.make(self.tg_id, purpose_tg_id, self.text.answer_user_name(data.purpose), data.news_paper.name),
                reply_markup=self.IKB.back_to_reader(data.news_paper.id, purpose_tg_id),
            )
        ])

    async def fire_editor(self, news_paper_id: int, purpose_tg_id: int):
        data = await self.logic.fire_editor(news_paper_id, purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.fire(self.tg_id, purpose_tg_id, self.text.answer_user_name(data.purpose), data.news_paper.name),
                reply_markup=self.IKB.back_to_reader(data.news_paper.id, purpose_tg_id),
            )
        ])
