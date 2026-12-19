from app.command_metadata import COMMAND_METADATA
from app.tg.callback.setting_list import ChatListCall
from aiogram import F, Router
from aiogram.filters import Command
from telegram_click_aio.decorator import command
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from aiogram.types import Message, CallbackQuery
from app.service.chat import ChatService
from app.tg.middlewares import ServiceMiddleware
from app.tg.callback.chat import (
    ChatSettingsCall, ChatSettingsRedactCall, ChatSettingsDefaultCall,
    ChatSettingsModeCall, ChatSettingsGroupCall, ChatSettingsGroupDefaultCall,
    ChatSettingEditCall, ChatInfoCall, ChatDeleteCall,
)
from app.tg.fsm.state import ChatState

chat_router = Router(name='chat_settings')
chat_router.message.middleware(ServiceMiddleware(ChatService))
chat_router.callback_query.middleware(ServiceMiddleware(ChatService))


@chat_router.message(Command('chat'))
@command(
    name='chat',
    description=COMMAND_METADATA['chat']['description'],
    arguments=[],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def chat_command(message: Message, service: ChatService):
    await service.chat_info()


@chat_router.callback_query(ChatInfoCall.filter())
async def chat_info_call(callback: CallbackQuery, service: ChatService):
    await service.chat_info()


@chat_router.callback_query(ChatDeleteCall.filter())
async def chat_delete_call(callback: CallbackQuery, callback_data: ChatDeleteCall, service: ChatService):
    await service.delete_chat(callback_data.chat_id, callback_data.confirmed)


@chat_router.callback_query(ChatSettingsCall.filter())
async def chat_settings_call(callback: CallbackQuery, callback_data: ChatSettingsCall, service: ChatService):
    await service.get_chat_settings()


@chat_router.callback_query(ChatSettingsRedactCall.filter())
async def chat_settings_redact_call(callback: CallbackQuery, callback_data: ChatSettingsRedactCall, service: ChatService):
    await service.to_redact_chat_settings()


@chat_router.callback_query(ChatSettingsDefaultCall.filter())
async def chat_settings_default_call(callback: CallbackQuery, callback_data: ChatSettingsDefaultCall, service: ChatService):
    await service.default_chat_settings(callback_data.tag, callback_data.is_all)


@chat_router.callback_query(ChatSettingsModeCall.filter())
async def chat_settings_mode_call(callback: CallbackQuery, callback_data: ChatSettingsModeCall, service: ChatService):
    await service.get_chat_settings(is_json=callback_data.is_json)


@chat_router.callback_query(ChatSettingsGroupDefaultCall.filter())
async def settings_group_default_call(
    callback: CallbackQuery,
    callback_data: ChatSettingsGroupDefaultCall,
    service: ChatService,
):
    await service.default_chat_settings_group(callback_data.tag)


@chat_router.callback_query(ChatSettingsGroupCall.filter())
async def chat_settings_group_call(callback: CallbackQuery, callback_data: ChatSettingsGroupCall, service: ChatService):
    await service.get_chat_settings(is_json=False, group_tag=callback_data.tag)


@chat_router.callback_query(ChatSettingEditCall.filter())
async def chat_setting_edit_call(callback: CallbackQuery, callback_data: ChatSettingEditCall, service: ChatService):
    await service.edit_chat_setting(callback_data.tag)


@chat_router.message(ChatState.settings, F.text, ~F.text.startswith('/'))
async def chat_settings_text(message: Message, service: ChatService):
    msg0 = await service.fsm.get_message()
    saved = await service.redact_chat_settings()
    if saved is False:
        return
    await service.fsm.set_state()
    await service.bot.delete_message(*msg0)
    await service.fsm.remove_message()


@chat_router.message(ChatState.setting_text, F.text, ~F.text.startswith('/'))
async def chat_setting_text(message: Message, service: ChatService):
    await service.redact_chat_setting_text()


@chat_router.callback_query(ChatListCall.filter())
async def setting_list_call(callback: CallbackQuery, callback_data: ChatListCall, service: ChatService):
    await service.list_action(callback_data)


@chat_router.message(ChatState.setting_list_input, F.text, ~F.text.startswith('/'))
async def setting_list_input(message: Message, service: ChatService):
    await service.list_input()
