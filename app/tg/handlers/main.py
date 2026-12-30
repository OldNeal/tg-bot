from app.command_metadata import COMMAND_METADATA
from app.tg.callback.setting_list import UserListCall
from telegram_click_aio.decorator import command
from aiogram.types import Message, CallbackQuery
from aiogram import Router, F
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram import flags

from app.service.main import MainService
from app.validate.tg import AnswerBody
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.args import Optionals, Requireds
from app.tg.middlewares import ServiceMiddleware
from app.tg.callback.base import MenuCall
from app.tg.callback.message import NotificationDisableCall, NotificationReadCall
from app.tg.buttons.message import NotificationIKB
from app.tg.callback.account_link import DiscordUnlinkCall
from app.tg.callback.main import (
    MainInfoCall,
    MainInfoByIdCall,
    MainInfoPhotoCall,
    MainInfoTextCall,
    MainInfoFromMemberCall,
    MainInfoFromListMemberCall,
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
    MainUsersPageCall,
    MainUsersContextPageCall,
    MainUsersSearchCall,
    MainUsersSearchFieldCall,
    MyStateCall,
)
from app.tg.fsm.state import MainState
from app.tg.fsm.utils import MainFSM
from app.tg.deep.base import MenuDeep
from app.tg.handlers.beyonder import beyonder_router
from app.tg.handlers.history_edit import history_edit_router
from app.tg.handlers.wiki import wiki_router
from app.tg.handlers.organ import organ_router
from app.tg.callback.organ import OrganMemberFromMembersCall
from app.tg.handlers.buffs import buffs_router
from app.tg.handlers.stats import stats_router
from app.tg.handlers.news_paper import news_paper_router
from app.tg.handlers.question import question_router
from app.tg.handlers.activity import activity_router
from app.tg.handlers.items import items_router
from app.tg.handlers.chat import chat_router
from app.tg.handlers.promocode import promocode_router
from app.tg.handlers.account_link import account_link_router
from app.tg.handlers.achievement import achievement_router
from app.tg.handlers.buff_admin import buff_admin_router
from app.tg.handlers.shop import shop_router
from app.tg.handlers.llm_chat import llm_chat_router

main_router = Router()
main_router.message.middleware(ServiceMiddleware(MainService))
main_router.callback_query.middleware(ServiceMiddleware(MainService))
main_router.include_routers(
    llm_chat_router,
    account_link_router,
    achievement_router,
    buff_admin_router,
    shop_router,
    chat_router,
    history_edit_router,
    beyonder_router,
    organ_router,
    wiki_router,
    stats_router,
    buffs_router,
    news_paper_router,
    question_router,
    items_router,
    activity_router,
    promocode_router,
)


@main_router.callback_query(NotificationReadCall.filter())
async def notification_read(callback: CallbackQuery, callback_data: NotificationReadCall):
    await callback.message.edit_reply_markup(
        reply_markup=NotificationIKB(callback_data.tg_id).notification(read=True),
    )
    await callback.answer('Отмечено как прочитанное')


@main_router.callback_query(NotificationDisableCall.filter())
async def notification_disable(
    callback: CallbackQuery, callback_data: NotificationDisableCall, service: MainService,
):
    await service.disable_notifications()
    await callback.message.edit_reply_markup(
        reply_markup=NotificationIKB(callback_data.tg_id).notification(read=True, disabled=True),
    )
    await callback.answer('Уведомления отключены. Включить: /settings', show_alert=True)


@main_router.message(CommandStart(deep_link=False), F.chat.type == ChatType.PRIVATE)
async def start(message: Message, service: MainService):
    await service.start()


@main_router.message(Command('menu'))
async def menu(message: Message, service: MainService):
    await service.menu()


@main_router.message(Command('settings'))
@command(
    name='settings',
    description=COMMAND_METADATA['settings']['description'],
    arguments=[],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def user_settings_command(message: Message, service: MainService):
    await service.get_user_settings()


@main_router.message(CommandStart(deep_link=True), MenuDeep.filter())
async def menu(message: Message, service: MainService, message_id: int | None = None, chat_id: int | None = None):
    await service.menu()
    if message_id and chat_id:
        await service.bot.delete_message(chat_id, message_id)

@main_router.message(Command('user'))
@command(
    name='user',
    description=COMMAND_METADATA['user']['description'],
    arguments=[
        Optionals.user_id, 
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
        ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def users_command(
    message: Message,
    service: MainService,
    user_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.user_info(user_id)


@main_router.message(Command('update'))
@command(
    name='update',
    description=COMMAND_METADATA['update']['description'],
    arguments=[],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def update_user_command(message: Message, service: MainService):
    await service.update_user()


@main_router.message(Command('users'))
@command(
    name='users',
    description=COMMAND_METADATA['users']['description'],
    arguments=[Optionals.is_admin],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def users_command(
    message: Message,
    service: MainService,
    is_admin: bool = False,
):
    await service.users()


@main_router.message(Command('deleteuser'))
@command(
    name='deleteuser',
    description=COMMAND_METADATA['deleteuser']['description'],
    arguments=[Optionals.user_id, Optionals.is_admin],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def delete_user_command(
    message: Message,
    service: MainService,
    user_id: int | None = None,
    is_admin: bool = False,
):
    await service.confirm_user_delete(user_id)


@main_router.callback_query(MainUsersCall.filter())
async def users_list_call(
    callback: CallbackQuery,
    callback_data: MainUsersCall,
    service: MainService,
):
    await service.users()


@main_router.callback_query(MainUsersSearchCall.filter())
async def users_search_call(
    callback: CallbackQuery,
    callback_data: MainUsersSearchCall,
    service: MainService,
):
    await service.users_search_fields()


@main_router.callback_query(MainUsersSearchFieldCall.filter())
async def users_search_field_call(
    callback: CallbackQuery,
    callback_data: MainUsersSearchFieldCall,
    service: MainService,
):
    await service.to_users_search(callback_data.field)


@main_router.callback_query(MainUsersPageCall.filter())
async def users_page_call(
    callback: CallbackQuery,
    callback_data: MainUsersPageCall,
    service: MainService,
):
    await service.users_page(callback_data.page)


async def is_users_search_input(message: Message, state: FSMContext):
    return await MainFSM(state).is_prompt_reply(message)


@main_router.message(MainState.users_search, F.text, ~F.text.startswith('/'), is_users_search_input)
@flags.is_message_delete(False)
async def users_search_text(
    message: Message,
    state: FSMContext,
    service: MainService,
):
    await service.search_users()


@main_router.callback_query(MainUserDeleteCall.filter())
async def user_delete_call(
    callback: CallbackQuery,
    callback_data: MainUserDeleteCall,
    service: MainService,
):
    if callback_data.confirmed is None:
        await service.confirm_user_delete(callback_data.user_id)
    elif callback_data.confirmed:
        await service.delete_user(callback_data.user_id, confirmed=True)
    else:
        await service.delete_user(callback_data.user_id, confirmed=False)


@main_router.callback_query(MainUserInfoCall.filter())
async def user_info_call(
    callback: CallbackQuery,
    callback_data: MainUserInfoCall,
    service: MainService,
):
    await service.user_info(callback_data.user_id)


@main_router.callback_query(MainUserDiscordCall.filter())
async def user_discord_call(callback: CallbackQuery, callback_data: MainUserDiscordCall, service: MainService):
    await service.user_info(callback_data.user_id, show_discord=True)


@main_router.callback_query(DiscordUnlinkCall.filter())
async def discord_unlink_call(callback: CallbackQuery, callback_data: DiscordUnlinkCall, service: MainService):
    await service.unlink_discord(callback_data.discord_id, confirmed=callback_data.confirmed)


@main_router.callback_query(MainUserSettingsCall.filter())
async def user_settings_call(callback: CallbackQuery, callback_data: MainUserSettingsCall, service: MainService):
    await service.get_user_settings()


@main_router.callback_query(MainUserSettingsRedactCall.filter())
async def user_settings_redact_call(callback: CallbackQuery, callback_data: MainUserSettingsRedactCall, service: MainService):
    await service.to_redact_user_settings()


@main_router.callback_query(MainUserSettingsDefaultCall.filter())
async def user_settings_default_call(callback: CallbackQuery, callback_data: MainUserSettingsDefaultCall, service: MainService):
    await service.default_user_settings(callback_data.tag, callback_data.is_all)


@main_router.callback_query(MainUserSettingsModeCall.filter())
async def user_settings_mode_call(callback: CallbackQuery, callback_data: MainUserSettingsModeCall, service: MainService):
    await service.get_user_settings(is_json=callback_data.is_json)


@main_router.callback_query(MainUserSettingsGroupDefaultCall.filter())
async def settings_group_default_call(
    callback: CallbackQuery,
    callback_data: MainUserSettingsGroupDefaultCall,
    service: MainService,
):
    await service.default_user_settings_group(callback_data.tag)


@main_router.callback_query(MainUserSettingsGroupCall.filter())
async def user_settings_group_call(callback: CallbackQuery, callback_data: MainUserSettingsGroupCall, service: MainService):
    await service.get_user_settings(is_json=False, group_tag=callback_data.tag)


@main_router.callback_query(MainUserSettingEditCall.filter())
async def user_setting_edit_call(callback: CallbackQuery, callback_data: MainUserSettingEditCall, service: MainService):
    await service.edit_user_setting(callback_data.tag)


@main_router.message(MainState.settings, F.text, ~F.text.startswith('/'))
async def user_settings_text(message: Message, service: MainService):
    msg0 = await service.fsm.get_message()
    saved = await service.redact_user_settings()
    if saved is False:
        return
    await service.fsm.set_state()
    await service.bot.delete_message(*msg0)
    await service.fsm.remove_message()


@main_router.message(MainState.setting_text, F.text, ~F.text.startswith('/'))
async def user_setting_text(message: Message, service: MainService):
    await service.redact_user_setting_text()


@main_router.callback_query(MenuCall.filter(F.where == 'main'))
async def menu_call(callback: CallbackQuery, callback_data: MenuCall, service: MainService):
    await service.menu()


@main_router.callback_query(MenuCall.filter(F.where == 'info'))
async def info_call(callback: CallbackQuery, callback_data: MenuCall, service: MainService):
    await service.info()

@main_router.callback_query(MenuCall.filter(F.where == 'user'))
async def user_call(callback: CallbackQuery, callback_data: MenuCall, service: MainService):
    await service.user_info()

@main_router.callback_query(MenuCall.filter(F.where == 'users'))
async def users_call(callback: CallbackQuery, callback_data: MenuCall, service: MainService):
    await service.users()

@main_router.callback_query(MainInfoTextCall.filter())
async def info_text(callback: CallbackQuery, callback_data: MainInfoTextCall, service: MainService):
    await service.info_text(callback_data.user_id)


@main_router.callback_query(MainInfoPhotoCall.filter())
async def info_photo(callback: CallbackQuery, callback_data: MainInfoPhotoCall, service: MainService):
    await service.info_photo(callback_data.user_id)


@main_router.callback_query(MainInfoByIdCall.filter())
async def info_by_id(callback: CallbackQuery, callback_data: MainInfoByIdCall, service: MainService):
    await service.info(user_id=callback_data.user_id)

@main_router.callback_query(MainInfoFromMemberCall.filter())
async def info_from_member(callback: CallbackQuery, callback_data: MainInfoFromMemberCall, service: MainService):
    await service.info(user_id=callback_data.user_id, from_member=True)

@main_router.callback_query(MainInfoFromListMemberCall.filter())
async def info_from_list_member(callback: CallbackQuery, callback_data: MainInfoFromListMemberCall, service: MainService):
    back = OrganMemberFromMembersCall(user_id=callback_data.user_id, page=callback_data.page, context_ref=callback_data.context_ref, tg_id=service.tg_id)
    await service.info(user_id=callback_data.user_id, from_member=True, back_callback=back)


@main_router.callback_query(MainInfoCall.filter())
async def main_info_call(callback: CallbackQuery, callback_data: MainInfoCall, service: MainService):
    await service.info(purpose_tg_id=callback_data.purpose_tg_id)


@main_router.message(Command('info'))
@command(
    name='info',
    description=COMMAND_METADATA['info']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: MainService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.info(purpose_tg_id=purpose_tg_id)


@main_router.message(Command('ping'))
@command(
    name='ping',
    description=COMMAND_METADATA['ping']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: MainService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.ping()


@main_router.message(Command('mystate'))
@command(
    name='mystate',
    description=COMMAND_METADATA['mystate']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: MainService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.my_state()


@main_router.callback_query(MyStateCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: MyStateCall,
    service: MainService
):
    await service.my_state()


@main_router.message(Command('mystateclear'))
@command(
    name='mystateclear',
    description=COMMAND_METADATA['mystateclear']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: MainService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.my_state_clear()


@main_router.message(Command('mystatepop'))
@command(
    name='mystatepop',
    description=COMMAND_METADATA['mystatepop']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: MainService,
    command: CommandObject,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.my_state_pop(command)


@main_router.callback_query(UserListCall.filter())
async def setting_list_call(callback: CallbackQuery, callback_data: UserListCall, service: MainService):
    await service.list_action(callback_data)


@main_router.message(MainState.setting_list_input, F.text, ~F.text.startswith('/'))
async def setting_list_input(message: Message, service: MainService):
    await service.list_input()

@main_router.callback_query(MainUsersContextPageCall.filter())
async def users_context_page(callback: CallbackQuery, callback_data: MainUsersContextPageCall, service: MainService):
    await service.users_page(callback_data.page, context_ref=callback_data.context_ref)
