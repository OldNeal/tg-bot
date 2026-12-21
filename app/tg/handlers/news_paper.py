from app.command_metadata import COMMAND_METADATA
from app.tg.callback.setting_list import PaperListCall
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.news_paper import NewsPaperService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.args import Optionals, Requireds
from app.tg.callback.base import MenuCall
from app.tg.callback.news_paper import (
    NewsPaperFireEditorCall,
    NewsPaperGiveCall,
    NewsPaperInfoCall,
    NewsPaperInfoDescCall,
    NewsPaperActionCall,
    NewsPaperCreateCall,
    NewsPaperMenuCall,
    NewsPaperMakeEditorCall,
    NewsPaperCaptureCall,
    NewsPaperNotifyCall,
    NewsPaperPageCall,
    NewsPaperContextPageCall,
    NewsPaperSearchCall,
    NewsPaperSubscribeCall,
    NewsPaperSettingsCall,
    NewsPaperSettingsDefaultCall,
    NewsPaperSettingsRedactCall,
    NewsPaperSettingsModeCall,
    NewsPaperSettingsGroupCall,
    NewsPaperSettingsGroupDefaultCall,
    NewsPaperSettingEditCall,
    NewsPaperUnsubscribeCall,
    ReaderCall,
    NewsPaperDeleteCall,
)
from app.tg.fsm.state import NewsPaperState
from app.tg.middlewares import ServiceMiddleware

news_paper_router = Router()
news_paper_router.message.middleware(ServiceMiddleware(NewsPaperService))
news_paper_router.callback_query.middleware(ServiceMiddleware(NewsPaperService))


@news_paper_router.callback_query(MenuCall.filter(F.where == 'newspaper'))
async def main_menu_call(callback: CallbackQuery, callback_data: MenuCall, service: NewsPaperService):
    await service.menu()


@news_paper_router.message(Command('newspaper'), F.text.contains('search'))
@command(
    name='newspaper search',
    description=COMMAND_METADATA['newspaper search']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.value,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def search(
    message: Message,
    service: NewsPaperService,
    mode: str,
    value: str,
    to_json: bool = False
):
    await service.search(value=value)

@news_paper_router.callback_query(NewsPaperSearchCall.filter())
async def search_call(callback: CallbackQuery, callback_data: NewsPaperSearchCall, service: NewsPaperService):
    await service.to_enter_search()

@news_paper_router.callback_query(NewsPaperCreateCall.filter())
async def create_call(
    callback: CallbackQuery,
    callback_data: NewsPaperCreateCall,
    service: NewsPaperService,
):
    await service.to_enter_name_for_create()

@news_paper_router.callback_query(NewsPaperMenuCall.filter())
async def menu_call(
    callback: CallbackQuery,
    callback_data: NewsPaperMenuCall,
    service: NewsPaperService,
):
    await service.menu()

@news_paper_router.callback_query(NewsPaperPageCall.filter())
async def search_call(callback: CallbackQuery, callback_data: NewsPaperPageCall, service: NewsPaperService):
    if callback_data.mode == 'all':
        await service.all(page=callback_data.page)
    elif callback_data.mode == 'list':
        await service.list(page=callback_data.page)
    elif callback_data.mode == 'editors':
        await service.editors(page=callback_data.page)
    elif callback_data.mode == 'readers':
        if callback_data.news_paper_id is None:
            raise ValueError('Не указан ID газеты для списка читателей')
        await service.readers(
            news_paper_id=callback_data.news_paper_id,
            page=callback_data.page,
        )
    elif callback_data.mode in {'subscribe', 'unsubscribe', 'notify', 'make_editor', 'fire_editor'}:
        await service.select_news_paper(callback_data.mode, page=callback_data.page)
    else:
        await service.search(page=callback_data.page)

@news_paper_router.callback_query(NewsPaperActionCall.filter())
async def action_call(
    callback: CallbackQuery,
    callback_data: NewsPaperActionCall,
    service: NewsPaperService,
):
    await service.run_news_paper_action(
        callback_data.action,
        callback_data.news_paper_id,
    )

@news_paper_router.callback_query(NewsPaperInfoCall.filter())
async def search_call(callback: CallbackQuery, callback_data: NewsPaperInfoCall, service: NewsPaperService):
    await service.info(news_paper_id=callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperInfoDescCall.filter())
async def info_description_call(
    callback: CallbackQuery,
    callback_data: NewsPaperInfoDescCall,
    service: NewsPaperService,
):
    await service.info_description(news_paper_id=callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperSubscribeCall.filter())
async def subscribe_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSubscribeCall,
    service: NewsPaperService,
):
    await service.subscribe(callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperUnsubscribeCall.filter(F.accert == True))
async def confirm_unsubscribe_call(
    callback: CallbackQuery,
    callback_data: NewsPaperUnsubscribeCall,
    service: NewsPaperService,
):
    await service.unsubscribe(callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperUnsubscribeCall.filter(F.cancel == True))
async def cancel_unsubscribe_call(
    callback: CallbackQuery,
    callback_data: NewsPaperUnsubscribeCall,
    service: NewsPaperService,
):
    await service.info(callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperUnsubscribeCall.filter())
async def unsubscribe_call(
    callback: CallbackQuery,
    callback_data: NewsPaperUnsubscribeCall,
    service: NewsPaperService,
):
    await service.to_unsubscribe(callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperNotifyCall.filter())
async def notify_call(
    callback: CallbackQuery,
    callback_data: NewsPaperNotifyCall,
    service: NewsPaperService,
):
    await service.to_notify(callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperCaptureCall.filter())
async def capture_call(
    callback: CallbackQuery,
    callback_data: NewsPaperCaptureCall,
    service: NewsPaperService,
):
    await service.capture(callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperDeleteCall.filter(F.accert == True))
async def delete_news_paper_confirmed(callback: CallbackQuery, callback_data: NewsPaperDeleteCall, service: NewsPaperService):
    await service.delete_news_paper(callback_data.news_paper_id, confirmed=True)

@news_paper_router.callback_query(NewsPaperDeleteCall.filter(F.cancel == True))
async def delete_news_paper_cancelled(callback: CallbackQuery, callback_data: NewsPaperDeleteCall, service: NewsPaperService):
    await service.info(callback_data.news_paper_id)

@news_paper_router.callback_query(NewsPaperDeleteCall.filter())
async def delete_news_paper_prompt(callback: CallbackQuery, callback_data: NewsPaperDeleteCall, service: NewsPaperService):
    await service.delete_news_paper(callback_data.news_paper_id)

@news_paper_router.message(NewsPaperState.search, F.text, ~F.text.startswith('/'))
async def search_text_state(message: Message, service: NewsPaperService):
    prompt_message = await service.fsm.get_message()
    await service.to_search()
    await service.fsm.set_state()
    await service.bot.delete_message(*prompt_message)
    await service.fsm.remove_message()


@news_paper_router.message(Command('newspaper'), F.text.contains('settings'))
@command(
    name='newspaper settings',
    description=COMMAND_METADATA['newspaper settings']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Requireds.news_paper_id,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def settings(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None,
    to_json: bool = False,
):
    await service.get_settings(news_paper_id=id)


@news_paper_router.callback_query(NewsPaperSettingsCall.filter())
async def settings_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSettingsCall,
    service: NewsPaperService,
):
    await service.get_settings(news_paper_id=callback_data.news_paper_id)


@news_paper_router.callback_query(NewsPaperSettingsModeCall.filter())
async def settings_mode_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSettingsModeCall,
    service: NewsPaperService,
):
    await service.get_settings(
        news_paper_id=callback_data.news_paper_id,
        is_json=callback_data.is_json,
    )


@news_paper_router.callback_query(NewsPaperSettingsGroupDefaultCall.filter())
async def settings_group_default_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSettingsGroupDefaultCall,
    service: NewsPaperService,
):
    await service.default_settings_group(callback_data.news_paper_id, callback_data.tag)


@news_paper_router.callback_query(NewsPaperSettingsGroupCall.filter())
async def settings_group_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSettingsGroupCall,
    service: NewsPaperService,
):
    await service.get_settings(
        news_paper_id=callback_data.news_paper_id,
        is_json=False,
        group_tag=callback_data.tag,
    )


@news_paper_router.callback_query(NewsPaperSettingEditCall.filter())
async def setting_edit_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSettingEditCall,
    service: NewsPaperService,
):
    await service.edit_setting(callback_data.news_paper_id, callback_data.tag)


@news_paper_router.callback_query(NewsPaperSettingsRedactCall.filter())
async def settings_redact_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSettingsRedactCall,
    service: NewsPaperService,
):
    await service.to_redact_settings(callback_data.news_paper_id)


@news_paper_router.callback_query(NewsPaperSettingsDefaultCall.filter())
async def settings_default_call(
    callback: CallbackQuery,
    callback_data: NewsPaperSettingsDefaultCall,
    service: NewsPaperService,
):
    await service.default_settings(
        callback_data.news_paper_id,
        tag=callback_data.tag,
        is_all=callback_data.is_all,
    )


@news_paper_router.message(NewsPaperState.settings, F.text, ~F.text.startswith('/'))
async def settings_text_state(message: Message, service: NewsPaperService):
    prompt_message = await service.fsm.get_message()
    saved = await service.redact_settings()
    if saved is False:
        return
    await service.fsm.set_state()
    await service.bot.delete_message(*prompt_message)
    await service.fsm.remove_message()


@news_paper_router.message(NewsPaperState.setting_text, F.text, ~F.text.startswith('/'))
async def setting_text_state(message: Message, service: NewsPaperService):
    await service.redact_setting_text()


@news_paper_router.message(Command('newspaper'), F.text.contains('all'))
@command(
    name='newspaper all',
    description=COMMAND_METADATA['newspaper all']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def all_newspapers(
    message: Message,
    service: NewsPaperService,
    mode: str,
    to_json: bool = False,
):
    await service.all()


@news_paper_router.message(Command('newspaper'), F.text.contains('list'))
@command(
    name='newspaper list',
    description=COMMAND_METADATA['newspaper list']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def list_newspapers(
    message: Message,
    service: NewsPaperService,
    mode: str,
    to_json: bool = False
):
    await service.list()


@news_paper_router.message(Command('newspaper'), F.text.contains('editors'))
@command(
    name='newspaper editors',
    description=COMMAND_METADATA['newspaper editors']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def editors(
    message: Message,
    service: NewsPaperService,
    mode: str,
    to_json: bool = False
):
    await service.editors()


@news_paper_router.message(Command('newspaper'), F.text.contains('info'))
@command(
    name='newspaper info',
    description=COMMAND_METADATA['newspaper info']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.optional_news_paper_id,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def info(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None,
    to_json: bool = False
):
    await service.info(news_paper_id=id)


@news_paper_router.message(Command('newspaper'), F.text.contains('capture'))
@command(
    name='newspaper capture',
    description=COMMAND_METADATA['newspaper capture']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Requireds.news_paper_id,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def capture(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int,
):
    await service.capture(news_paper_id=id)


@news_paper_router.message(Command('newspaper'), F.text.contains('readers'))
@command(
    name='newspaper readers',
    description=COMMAND_METADATA['newspaper readers']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.news_paper_id,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def readers(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None,
    to_json: bool = False
):
    await service.readers(news_paper_id=id)

@news_paper_router.callback_query(ReaderCall.filter())
async def settings_call(
    callback: CallbackQuery,
    callback_data: ReaderCall,
    service: NewsPaperService,
):
    await service.reader(callback_data.news_paper_id, callback_data.purpose_tg_id)

@news_paper_router.callback_query(NewsPaperMakeEditorCall.filter())
async def make_editor_call(
    callback: CallbackQuery,
    callback_data: NewsPaperMakeEditorCall,
    service: NewsPaperService,
):
    await service.make_editor(
        callback_data.news_paper_id,
        callback_data.purpose_tg_id,
    )

@news_paper_router.callback_query(NewsPaperFireEditorCall.filter())
async def fire_editor_call(
    callback: CallbackQuery,
    callback_data: NewsPaperFireEditorCall,
    service: NewsPaperService,
):
    await service.fire_editor(
        callback_data.news_paper_id,
        callback_data.purpose_tg_id,
    )

@news_paper_router.callback_query(NewsPaperGiveCall.filter(F.accert == True))
async def give_news_paper_call(
    callback: CallbackQuery,
    callback_data: NewsPaperGiveCall,
    service: NewsPaperService,
):
    await service.give(
        callback_data.news_paper_id,
        callback_data.purpose_tg_id,
    )

@news_paper_router.callback_query(NewsPaperGiveCall.filter(F.cancel == True))
async def cancel_give_news_paper_call(
    callback: CallbackQuery,
    callback_data: NewsPaperGiveCall,
    service: NewsPaperService,
):
    await service.reader(
        callback_data.news_paper_id,
        callback_data.purpose_tg_id,
    )

@news_paper_router.callback_query(NewsPaperGiveCall.filter())
async def to_give_news_paper_call(
    callback: CallbackQuery,
    callback_data: NewsPaperGiveCall,
    service: NewsPaperService,
):
    await service.to_give(
        callback_data.news_paper_id,
        callback_data.purpose_tg_id,
    )

@news_paper_router.message(Command('newspaper'), F.text.contains('create'))
@command(
    name='newspaper create',
    description=COMMAND_METADATA['newspaper create']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.news_paper_name,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def create(
    message: Message,
    service: NewsPaperService,
    mode: str,
    name: str | None = None,
    to_json: bool = False
):
    await service.create(name=name)


@news_paper_router.message(NewsPaperState.create, F.text, ~F.text.startswith('/'))
async def create_text_state(message: Message, service: NewsPaperService):
    prompt_message = await service.fsm.get_message()
    await service.enter_name_for_create()
    await service.fsm.set_state()
    await service.bot.delete_message(*prompt_message)
    await service.fsm.remove_message()


@news_paper_router.message(Command('newspaper'), F.text.contains('subscribe'), F.text.not_contains('unsubscribe'))
@news_paper_router.message(Command('newspaper'), F.text.contains('sub'), F.text.not_contains('unsub'))
@command(
    name='newspaper subscribe',
    description=COMMAND_METADATA['newspaper subscribe']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.optional_news_paper_id,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def subscribe(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None,
    to_json: bool = False
):
    await service.subscribe(news_paper_id=id)


@news_paper_router.message(Command('newspaper'), F.text.contains('unsubscribe'))
@news_paper_router.message(Command('newspaper'), F.text.contains('unsub'))
@command(
    name='newspaper unsubscribe',
    description=COMMAND_METADATA['newspaper unsubscribe']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.optional_news_paper_id,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def unsubscribe(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None,
    to_json: bool = False
):
    await service.unsubscribe(news_paper_id=id)


@news_paper_router.message(Command('newspaper'), F.text.contains('notify'))
@command(
    name='newspaper notify',
    description=COMMAND_METADATA['newspaper notify']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.optional_news_paper_id,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def notify(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None
):
    await service.notify(news_paper_id=id)


@news_paper_router.message(Command('newspaper'), F.text.contains('make'))
@command(
    name='newspaper make',
    description=COMMAND_METADATA['newspaper make']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.optional_news_paper_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def make_editor(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False
):
    await service.make_editor(news_paper_id=id, purpose_tg_id=purpose_tg_id)


@news_paper_router.message(Command('newspaper'), F.text.contains('fire'))
@command(
    name='newspaper fire',
    description=COMMAND_METADATA['newspaper fire']['description'],
    arguments=[
        Requireds.news_paper_mode,
        Optionals.optional_news_paper_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def fire_editor(
    message: Message,
    service: NewsPaperService,
    mode: str,
    id: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False
):
    await service.fire_editor(news_paper_id=id, purpose_tg_id=purpose_tg_id)


@news_paper_router.message(Command('sub'))
@command(
    name='sub',
    description=COMMAND_METADATA['sub']['description'],
    arguments=[
        Optionals.news_paper_name,
        Optionals.optional_news_paper_id,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def subscribe_command(
    message: Message,
    service: NewsPaperService,
    name: str | None = None,
    id: int | None = None,
    to_json: bool = False,
):
    if name:
        await service.search(value=name, page=0, action_mode='subscribe')
    else:
        await service.subscribe(news_paper_id=id)


@news_paper_router.message(Command('unsub'))
@command(
    name='unsub',
    description=COMMAND_METADATA['unsub']['description'],
    arguments=[
        Optionals.optional_news_paper_id,
        Optionals.to_json,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def unsubscribe_command(
    message: Message,
    service: NewsPaperService,
    id: int | None = None,
    to_json: bool = False,
):
    await service.unsubscribe(news_paper_id=id)


@news_paper_router.message(Command('notify'))
@command(
    name='notify',
    description=COMMAND_METADATA['notify']['description'],
    arguments=[
        Optionals.optional_news_paper_id,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def notify_command(
    message: Message,
    service: NewsPaperService,
    id: int | None = None,
):
    await service.notify(news_paper_id=id)


@news_paper_router.message(Command('make'))
@command(
    name='make',
    description=COMMAND_METADATA['make']['description'],
    arguments=[
        Requireds.news_paper_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def make_editor_command(
    message: Message,
    service: NewsPaperService,
    id: int,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
):
    await service.make_editor(news_paper_id=id, purpose_tg_id=purpose_tg_id)


@news_paper_router.message(Command('fire'))
@command(
    name='fire',
    description=COMMAND_METADATA['fire']['description'],
    arguments=[
        Requireds.news_paper_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def fire_editor_command(
    message: Message,
    service: NewsPaperService,
    id: int,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
):
    await service.fire_editor(news_paper_id=id, purpose_tg_id=purpose_tg_id)

@news_paper_router.message(Command('newspaper'))
@command(
    name='newspaper',
    description=COMMAND_METADATA['newspaper']['description'],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def newspaper_menu(
    message: Message,
    service: NewsPaperService
):
    await service.menu()


@news_paper_router.callback_query(PaperListCall.filter())
async def setting_list_call(callback: CallbackQuery, callback_data: PaperListCall, service: NewsPaperService):
    await service.list_action(callback_data)


@news_paper_router.message(NewsPaperState.setting_list_input, F.text, ~F.text.startswith('/'))
async def setting_list_input(message: Message, service: NewsPaperService):
    await service.list_input()

@news_paper_router.callback_query(NewsPaperContextPageCall.filter())
async def news_paper_context_page(callback: CallbackQuery, callback_data: NewsPaperContextPageCall, service: NewsPaperService):
    await service.context_page(callback_data.page, callback_data.context_ref)
