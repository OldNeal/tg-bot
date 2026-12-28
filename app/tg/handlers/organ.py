from app.command_metadata import COMMAND_METADATA
from app.tg.callback.setting_list import OrganListCall
from app.tg.callback.warehouse import WarehouseCall
from app.tg.callback.recruit import RecruitCall, RecruitDeep
from app.service.recruit import recruit_dispatch, recruit_search_input
from telegram_click_aio.decorator import command
from aiogram import F, Router, flags
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import SimpleEventIsolation
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.types import CallbackQuery, Message

from app.tg.args import Optionals, Requireds
from app.tg.callback.base import MenuCall
from app.tg.callback.back_values import OrganBackValues
from app.tg.callback.organ import (
    OrganChronicleEventCall,
    OrganFeatureAction,
    OrganFeatureCall,
    OrganBackCall,
    OrganCaptureCall,
    OrganCreateCall,
    OrganExitCall,
    OrganGiveCall,
    OrganInfoCall,
    OrganInfoFromMemberCall,
    OrganInfoFromListCall,
    OrganCardContextCall,
    OrganCardMembersCall,
    OrganCardDescCall,
    OrganInfoDescCall,
    OrganInfoMembersCall,
    OrganKickCall,
    OrganLoginCall,
    OrganMemberCall,
    OrganMemberByIdCall,
    OrganMemberFromInfoCall,
    OrganMemberFromMembersCall,
    OrganMemberPageCall,
    OrganMembersContextPageCall,
    OrganMyCall,
    OrganPageCall,
    OrganListContextPageCall,
    OrganRankRedactCall,
    OrganSearchCall,
    OrganSettingCall,
    OrganSettingParametrDefaultCall,
    OrganSettingRedactCall,
    OrganSettingSubparameterCall,
    OrganSettingEditCall,
    OrganQuestWarehouseCall,
    OrganSettingModeCall,
    OrganSettingGroupCall,
    OrganSettingGroupDefaultCall,
    OrganTitulDeleteCall,
    OrganDeleteCall,
    OrganTitulRedactCall,
)
from app.tg.deep.base import OrganFeatureDeep
from app.tg.fsm.state import OrganState, OrganFeaturesState
from app.tg.middlewares import ServiceMiddleware
from app.service.organ import OrganService
from config import storage
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER

organ_router = Router()
organ_router.message.middleware(ServiceMiddleware(OrganService))
organ_router.callback_query.middleware(ServiceMiddleware(OrganService))


@organ_router.callback_query(MenuCall.filter(F.where == 'organ'))
async def menu_call(callback: CallbackQuery, callback_data: MenuCall, service: OrganService):
    await service.menu()


@organ_router.message(Command('member'))
@command(
    name='member',
    description=COMMAND_METADATA['member']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.member(purpose_tg_id=purpose_tg_id)


@organ_router.message(Command('organ'), F.text.contains('member'), F.text.not_contains('members'))
@command(
    name='organ member',
    description=COMMAND_METADATA['organ member']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.member(purpose_tg_id=purpose_tg_id)


@organ_router.callback_query(OrganMemberByIdCall.filter())
async def member_by_id(callback: CallbackQuery, callback_data: OrganMemberByIdCall, service: OrganService):
    await service.member(user_id=callback_data.user_id)

@organ_router.callback_query(OrganMemberFromInfoCall.filter())
async def member_from_info(callback: CallbackQuery, callback_data: OrganMemberFromInfoCall, service: OrganService):
    await service.member(user_id=callback_data.user_id, from_info=True)

@organ_router.callback_query(OrganMemberFromMembersCall.filter())
async def member_from_members(callback: CallbackQuery, callback_data: OrganMemberFromMembersCall, service: OrganService):
    back = OrganMembersContextPageCall(page=callback_data.page, context_ref=callback_data.context_ref, tg_id=service.tg_id)
    await service.member(user_id=callback_data.user_id, from_members=True, back_callback=back)


@organ_router.callback_query(OrganMemberCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganMemberCall,
    service: OrganService,
):
    await service.member(purpose_tg_id=callback_data.purpose_tg_id)


@organ_router.message(Command('organ'), F.text.contains('search'))
@command(
    name='organ search',
    description=COMMAND_METADATA['organ search']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.organ_value,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    value: str | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.search(value=value)


@organ_router.callback_query(OrganBackCall.filter(F.where == OrganBackValues.search))
async def call(
    callback: CallbackQuery,
    callback_data: OrganBackCall,
    service: OrganService,
):
    await service.search()


@organ_router.callback_query(OrganBackCall.filter(F.where == OrganBackValues.menu))
async def call(
    callback: CallbackQuery,
    callback_data: OrganBackCall,
    service: OrganService,
):
    await service.menu()


@organ_router.callback_query(OrganSearchCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganSearchCall,
    service: OrganService,
):
    await service.search(is_new_search=True)


@organ_router.message(OrganState.search, F.text, ~F.text.startswith('/'))
async def text_state(
    message: Message,
    state: FSMContext,
    service: OrganService,
):
    msg0 = await service.fsm.get_message()
    await service.to_search()
    await service.fsm.set_state()
    await service.bot.delete_message(*msg0)
    await service.fsm.remove_message()


@organ_router.callback_query(OrganPageCall.filter(F.is_search == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganPageCall,
    service: OrganService,
):
    await service.search(page=callback_data.page)


@organ_router.message(Command('organ'), F.text.contains('info'))
@command(
    name='organ info',
    description=COMMAND_METADATA['organ info']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.organ_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    organ_id: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.info(organ_id=organ_id, purpose_tg_id=purpose_tg_id)


@organ_router.callback_query(OrganBackCall.filter(F.where == OrganBackValues.info))
async def call(
    callback: CallbackQuery,
    callback_data: OrganBackCall,
    service: OrganService,
):
    await service.info(is_back=True)


@organ_router.callback_query(OrganInfoCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganInfoCall,
    service: OrganService,
):
    await service.info(
        organ_id=callback_data.organ_id,
        purpose_tg_id=callback_data.purpose_tg_id,
    )

@organ_router.callback_query(OrganInfoFromMemberCall.filter())
async def info_from_member(callback: CallbackQuery, callback_data: OrganInfoFromMemberCall, service: OrganService):
    back_type = OrganMemberFromInfoCall if callback_data.from_info else OrganMemberByIdCall
    await service.info(organ_id=callback_data.organ_id, back_callback=back_type(user_id=callback_data.user_id, tg_id=service.tg_id))

@organ_router.callback_query(OrganInfoFromListCall.filter())
async def info_from_list(callback: CallbackQuery, callback_data: OrganInfoFromListCall, service: OrganService):
    back = OrganListContextPageCall(page=callback_data.page, context_ref=callback_data.context_ref, tg_id=service.tg_id)
    await service.info(organ_id=callback_data.organ_id, back_callback=back)

@organ_router.callback_query(OrganCardContextCall.filter())
async def info_from_context(callback: CallbackQuery, callback_data: OrganCardContextCall, service: OrganService):
    context = await service.fsm.recall_navigation(callback_data.context_ref)
    if not context or not context.get('card_back'):
        return await callback.answer('Карточка устарела. Откройте её заново.', show_alert=True)
    await service.info(organ_id=callback_data.organ_id, back_callback=context['card_back'])

@organ_router.callback_query(OrganCardMembersCall.filter())
async def members_from_card(callback: CallbackQuery, callback_data: OrganCardMembersCall, service: OrganService):
    await service.info_members(organ_id=callback_data.organ_id, card_ref=callback_data.context_ref)

@organ_router.callback_query(OrganCardDescCall.filter())
async def description_from_card(callback: CallbackQuery, callback_data: OrganCardDescCall, service: OrganService):
    await service.info_description(organ_id=callback_data.organ_id, card_ref=callback_data.context_ref)

@organ_router.callback_query(OrganDeleteCall.filter(F.accert == True))
async def delete_organ_confirmed(callback: CallbackQuery, callback_data: OrganDeleteCall, service: OrganService):
    await service.delete_organ(callback_data.organ_id, confirmed=True)

@organ_router.callback_query(OrganDeleteCall.filter(F.cancel == True))
async def delete_organ_cancelled(callback: CallbackQuery, callback_data: OrganDeleteCall, service: OrganService):
    await service.info(organ_id=callback_data.organ_id)

@organ_router.callback_query(OrganDeleteCall.filter())
async def delete_organ_prompt(callback: CallbackQuery, callback_data: OrganDeleteCall, service: OrganService):
    await service.delete_organ(callback_data.organ_id)


@organ_router.message(Command('organ'), F.text.contains('members'))
@command(
    name='organ members',
    description=COMMAND_METADATA['organ members']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.organ_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    organ_id: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.info_members(organ_id=organ_id)


@organ_router.callback_query(OrganBackCall.filter(F.where == OrganBackValues.members))
async def call(
    callback: CallbackQuery,
    callback_data: OrganBackCall,
    service: OrganService,
):
    await service.info(is_back=True)


@organ_router.callback_query(OrganInfoMembersCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganInfoMembersCall,
    service: OrganService,
):
    await service.info_members(organ_id=callback_data.organ_id)


@organ_router.callback_query(OrganMemberPageCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganMemberPageCall,
    service: OrganService,
):
    await service.info_members(
        organ_id=callback_data.organ_id,
        page=callback_data.page,
    )


@organ_router.message(
    Command('organ'),
    F.text.contains('description') | F.text.contains('desc'),
)
@command(
    name='organ description',
    description=COMMAND_METADATA['organ description']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.organ_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    organ_id: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.info_description(organ_id=organ_id)


@organ_router.callback_query(OrganInfoDescCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganInfoDescCall,
    service: OrganService,
):
    await service.info_description(organ_id=callback_data.organ_id)


@organ_router.message(Command('organ'), F.text.contains('list'))
@command(
    name='organ list',
    description=COMMAND_METADATA['organ list']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.list()


@organ_router.callback_query(OrganBackCall.filter(F.where == OrganBackValues.list))
async def call(
    callback: CallbackQuery,
    callback_data: OrganBackCall,
    service: OrganService,
):
    await service.list()


@organ_router.callback_query(OrganPageCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganPageCall,
    service: OrganService,
):
    await service.list(page=callback_data.page)


@organ_router.message(Command('organ'), F.text.contains('top'))
@command(
    name='organ top',
    description=COMMAND_METADATA['organ top']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.top()


@organ_router.callback_query(OrganBackCall.filter(F.where == OrganBackValues.top))
async def call(
    callback: CallbackQuery,
    callback_data: OrganBackCall,
    service: OrganService,
):
    await service.top()


@organ_router.message(Command('login'))
@command(
    name='login',
    description=COMMAND_METADATA['login']['description'],
    arguments=[
        Optionals.organ_name,
        Optionals.organ_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    name: str | None = None,
    organ_id: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.login(organ_id=organ_id, name=name)


@organ_router.message(Command('organ'), F.text.contains('login'))
@command(
    name='organ login',
    description=COMMAND_METADATA['organ login']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.login()


@organ_router.callback_query(OrganLoginCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganLoginCall,
    service: OrganService,
):
    await service.login(organ_id=callback_data.organ_id)


@organ_router.message(Command('exit'))
@command(
    name='exit',
    description=COMMAND_METADATA['exit']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.to_exit()


@organ_router.message(Command('organ'), F.text.contains('exit'))
@command(
    name='organ exit',
    description=COMMAND_METADATA['organ exit']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.to_exit()


@organ_router.callback_query(OrganExitCall.filter(F.accert == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganExitCall,
    service: OrganService,
):
    await service.exit()


@organ_router.callback_query(OrganExitCall.filter(F.cancel == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganExitCall,
    service: OrganService,
):
    await service.cancel_exit()


@organ_router.callback_query(OrganExitCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganExitCall,
    service: OrganService,
):
    await service.to_exit()


@organ_router.message(
    Command('organ'),
    F.text.contains('create') | F.text.contains('new'),
)
@command(
    name='organ create',
    description=COMMAND_METADATA['organ create']['description'],
    arguments=[Requireds.organ_mode, Optionals.organ_name],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    name: str | None = None,
):
    await service.create(name=name)


@organ_router.callback_query(OrganCreateCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganCreateCall,
    service: OrganService,
):
    await service.to_enter_name_for_create()


@organ_router.message(OrganState.create, F.text, ~F.text.startswith('/'))
async def text_state(
    message: Message,
    state: FSMContext,
    service: OrganService,
):
    msg0 = await service.fsm.get_message()
    await service.enter_name_for_create()
    await service.fsm.set_state()
    await service.bot.delete_message(*msg0)
    await service.fsm.remove_message()


@organ_router.message(
    Command('organ'),
    F.text.contains('setting') | F.text.contains('settings'),
)
@command(
    name='organ setting',
    description=COMMAND_METADATA['organ setting']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.get_settings()


@organ_router.callback_query(OrganBackCall.filter(F.where == OrganBackValues.settings))
async def call(
    callback: CallbackQuery,
    callback_data: OrganBackCall,
    service: OrganService,
):
    await service.get_settings()


@organ_router.callback_query(OrganSettingCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganSettingCall,
    service: OrganService,
):
    await service.get_settings()


@organ_router.callback_query(OrganSettingRedactCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganSettingRedactCall,
    service: OrganService,
):
    await service.to_redact_settings()


@organ_router.callback_query(OrganSettingModeCall.filter())
async def setting_mode_call(
    callback: CallbackQuery,
    callback_data: OrganSettingModeCall,
    service: OrganService,
):
    await service.get_settings(is_json=callback_data.is_json)


@organ_router.callback_query(OrganSettingGroupDefaultCall.filter())
async def settings_group_default_call(
    callback: CallbackQuery,
    callback_data: OrganSettingGroupDefaultCall,
    service: OrganService,
):
    await service.default_settings_group(callback_data.tag)


@organ_router.callback_query(OrganSettingGroupCall.filter())
async def setting_group_call(
    callback: CallbackQuery,
    callback_data: OrganSettingGroupCall,
    service: OrganService,
):
    await service.get_settings(is_json=False, group_tag=callback_data.tag)


@organ_router.callback_query(OrganSettingEditCall.filter())
async def setting_edit_call(
    callback: CallbackQuery,
    callback_data: OrganSettingEditCall,
    service: OrganService,
):
    await service.edit_setting(callback_data.tag)


@organ_router.callback_query(OrganQuestWarehouseCall.filter())
async def quest_warehouse_call(callback: CallbackQuery, callback_data: OrganQuestWarehouseCall, service: OrganService):
    await service.quest_warehouse(callback_data.page, callback_data.warehouse_id if callback_data.select else None)


@organ_router.callback_query(OrganSettingSubparameterCall.filter())
async def setting_subparameter_call(
    callback: CallbackQuery,
    callback_data: OrganSettingSubparameterCall,
    service: OrganService,
):
    await service.edit_setting_subparameter(callback_data.tag, callback_data.subtag)


@organ_router.callback_query(OrganSettingParametrDefaultCall.filter(F.is_all == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganSettingParametrDefaultCall,
    service: OrganService,
):
    await service.default_settings(is_all=True)


@organ_router.callback_query(OrganSettingParametrDefaultCall.filter(F.is_all == False))
async def setting_parameter_default_call(
    callback: CallbackQuery,
    callback_data: OrganSettingParametrDefaultCall,
    service: OrganService,
):
    await service.default_settings(
        tag=callback_data.tag,
        subtag=callback_data.subtag,
    )


@organ_router.message(OrganState.settings, F.text, ~F.text.startswith('/'))
async def text_state(
    message: Message,
    state: FSMContext,
    service: OrganService,
):
    await service.redact_settings()


@organ_router.message(OrganState.setting_subparameter, F.text, ~F.text.startswith('/'))
async def setting_subparameter_text(message: Message, service: OrganService):
    await service.redact_setting_subparameter()


@organ_router.message(OrganState.setting_text, F.text, ~F.text.startswith('/'))
async def setting_text(message: Message, service: OrganService):
    await service.redact_setting_text()


@organ_router.message(Command('organ'), F.text.contains('capture'))
@command(
    name='organ capture',
    description=COMMAND_METADATA['organ capture']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.capture()


@organ_router.callback_query(OrganCaptureCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganCaptureCall,
    service: OrganService,
):
    await service.capture()


@organ_router.message(Command('uprank'))
@command(
    name='uprank',
    description=COMMAND_METADATA['uprank']['description'],
    arguments=[
        Optionals.rank,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    rank: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.uprank(purpose_tg_id=purpose_tg_id, rank=rank)


@organ_router.message(Command('organ'), F.text.contains('uprank'))
@command(
    name='organ uprank',
    description=COMMAND_METADATA['organ uprank']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.rank,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    rank: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.uprank(purpose_tg_id=purpose_tg_id, rank=rank)


@organ_router.message(Command('downrank'))
@command(
    name='downrank',
    description=COMMAND_METADATA['downrank']['description'],
    arguments=[
        Optionals.rank,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    rank: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.downrank(purpose_tg_id=purpose_tg_id, rank=rank)


@organ_router.message(Command('organ'), F.text.contains('downrank'))
@command(
    name='organ downrank',
    description=COMMAND_METADATA['organ downrank']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.rank,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    rank: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.downrank(purpose_tg_id=purpose_tg_id, rank=rank)


@organ_router.callback_query(OrganRankRedactCall.filter(F.operation == 'up'))
async def call(
    callback: CallbackQuery,
    callback_data: OrganRankRedactCall,
    service: OrganService,
):
    await service.uprank(purpose_tg_id=callback_data.purpose_tg_id)


@organ_router.callback_query(OrganRankRedactCall.filter(F.operation == 'down'))
async def call(
    callback: CallbackQuery,
    callback_data: OrganRankRedactCall,
    service: OrganService,
):
    await service.downrank(purpose_tg_id=callback_data.purpose_tg_id)


@organ_router.message(Command('organ'), F.text.contains('kick'))
@command(
    name='organ kick',
    description=COMMAND_METADATA['organ kick']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.kick(purpose_tg_id=purpose_tg_id)


@organ_router.callback_query(OrganKickCall.filter(F.accert == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganKickCall,
    service: OrganService,
):
    await service.accert_kick(callback_data.purpose_tg_id)


@organ_router.callback_query(OrganKickCall.filter(F.cancel == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganKickCall,
    service: OrganService,
):
    await service.cancel_kick()


@organ_router.callback_query(OrganKickCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganKickCall,
    service: OrganService,
):
    await service.kick(callback_data.purpose_tg_id)


@organ_router.message(
    Command('titul'),
    F.text.contains('delete') | F.text.contains('del'),
)
@command(
    name='titul delete',
    description=COMMAND_METADATA['titul delete']['description'],
    arguments=[
        Requireds.titul_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    titul_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.titul_delete(purpose_tg_id=purpose_tg_id)


@organ_router.message(
    Command('organ'),
    F.text.contains('titul delete') | F.text.contains('titul del'),
)
@command(
    name='organ titul delete',
    description=COMMAND_METADATA['organ titul delete']['description'],
    arguments=[
        Requireds.organ_mode,
        Requireds.titul_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    titul_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.titul_delete(purpose_tg_id=purpose_tg_id)


@organ_router.callback_query(OrganTitulDeleteCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganTitulDeleteCall,
    service: OrganService,
):
    await service.titul_delete(callback_data.purpose_tg_id)


@organ_router.message(Command('titul'), F.text.contains('redact'))
@command(
    name='titul redact',
    description=COMMAND_METADATA['titul redact']['description'],
    arguments=[
        Requireds.titul_mode,
        Optionals.titul,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    titul_mode: str,
    titul: str | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.titul(purpose_tg_id=purpose_tg_id, titul=titul)


@organ_router.message(Command('organ'), F.text.contains('titul redact'))
@command(
    name='organ titul redact',
    description=COMMAND_METADATA['organ titul redact']['description'],
    arguments=[
        Requireds.organ_mode,
        Requireds.titul_mode,
        Optionals.titul,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    titul_mode: str,
    titul: str | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.titul(purpose_tg_id=purpose_tg_id, titul=titul)


@organ_router.callback_query(OrganTitulRedactCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganTitulRedactCall,
    service: OrganService,
):
    await service.titul(purpose_tg_id=callback_data.purpose_tg_id)


@organ_router.message(OrganState.titul, F.text, ~F.text.startswith('/'))
async def text_state(
    message: Message,
    state: FSMContext,
    service: OrganService,
):
    msg0 = await service.fsm.get_message()
    await service.titul_redact()
    await service.fsm.set_state()
    await service.bot.delete_message(*msg0)
    await service.fsm.remove_message()


@organ_router.message(Command('titul'))
@command(
    name='titul',
    description=COMMAND_METADATA['titul']['description'],
    arguments=[
        Optionals.titul,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    titul: str | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.titul(purpose_tg_id=purpose_tg_id, titul=titul)


@organ_router.message(Command('organ'), F.text.contains('titul'))
@command(
    name='organ titul',
    description=COMMAND_METADATA['organ titul']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.titul(purpose_tg_id=purpose_tg_id)


@organ_router.message(Command('organ'), F.text.contains('give'))
@command(
    name='organ give',
    description=COMMAND_METADATA['organ give']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.to_give(purpose_tg_id=purpose_tg_id)


@organ_router.callback_query(OrganGiveCall.filter(F.accert == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganGiveCall,
    service: OrganService,
):
    await service.give(callback_data.purpose_tg_id)


@organ_router.callback_query(OrganGiveCall.filter(F.cancel == True))
async def call(
    callback: CallbackQuery,
    callback_data: OrganGiveCall,
    service: OrganService,
):
    await service.cancel_give()


@organ_router.callback_query(OrganGiveCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganGiveCall,
    service: OrganService,
):
    await service.to_give(callback_data.purpose_tg_id)


@organ_router.message(Command('organ'), F.text.contains('menu'))
@command(
    name='organ menu',
    description=COMMAND_METADATA['organ menu']['description'],
    arguments=[
        Requireds.organ_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_mode: str,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.menu()


@organ_router.message(Command('organ'))
@command(
    name='organ',
    description=COMMAND_METADATA['organ']['description'],
    arguments=[
        Optionals.organ_id,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: OrganService,
    organ_id: int | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.menu()


@organ_router.callback_query(OrganMyCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: OrganMyCall,
    service: OrganService,
):
    await service.my_organ()


form_isolation = storage.create_isolation() if isinstance(storage, RedisStorage) else SimpleEventIsolation()
FEATURE_ENTRIES = {'chronicle', 'announcements', 'quest', 'warehouses'}


@organ_router.callback_query(WarehouseCall.filter())
async def warehouse(callback: CallbackQuery, callback_data: WarehouseCall, service: OrganService, state: FSMContext):
    async with form_isolation.lock(state.key):
        await service.warehouse(callback_data)


@organ_router.callback_query(OrganFeatureCall.filter())
async def feature(
    callback: CallbackQuery, callback_data: OrganFeatureCall, service: OrganService, state: FSMContext,
):
    async with form_isolation.lock(state.key):
        await dispatch_feature(callback_data, service)


async def dispatch_feature(callback_data: OrganFeatureCall, service: OrganService):
    action = callback_data.action
    object_id = callback_data.object_id
    if action != 'announce_send':
        await service.clear_input()

    match action:
        case 'warehouses':
            await service.warehouse(WarehouseCall(tg_id=service.tg_id, organ_id=object_id, action='list'))
        case 'quest':
            await service.quest(callback_data)
        case 'quest_ranking':
            await service.quest_ranking(callback_data)
        case 'chronicle':
            await service.chronicle(callback_data)
        case 'chron_restore':
            await service.restore_chronicle(callback_data)
        case 'event_filter':
            await service.chronicle_filter(object_id)
        case 'announcements':
            await service.announcements()
        case 'announce_send':
            await service.confirm_announcement(object_id)
        case 'announce':
            await service.prompt_announcement()


@organ_router.message(
    CommandStart(deep_link=True), F.chat.type == ChatType.PRIVATE, OrganFeatureDeep.filter(),
)
async def open_private(
    message: Message, service: OrganService, state: FSMContext, action: OrganFeatureAction, object_id: int,
):
    if action in FEATURE_ENTRIES:
        async with form_isolation.lock(state.key):
            await dispatch_feature(OrganFeatureCall(
                tg_id=message.from_user.id, action=action, object_id=object_id,
            ), service)


@organ_router.callback_query(OrganChronicleEventCall.filter())
async def chronicle_event(
    callback: CallbackQuery, callback_data: OrganChronicleEventCall,
    service: OrganService, state: FSMContext,
):
    async with form_isolation.lock(state.key):
        await service.clear_input()
        await service.chronicle_event(callback_data)


@organ_router.message(OrganFeaturesState.input, F.text, ~F.text.startswith('/'))
async def enter(message: Message, service: OrganService, state: FSMContext):
    async with form_isolation.lock(state.key):
        if await state.get_state() == OrganFeaturesState.input.state:
            await service.enter(message.text)


@organ_router.callback_query(OrganListCall.filter())
async def setting_list_call(callback: CallbackQuery, callback_data: OrganListCall, service: OrganService):
    await service.list_action(callback_data)


@organ_router.message(OrganState.setting_list_input, F.text, ~F.text.startswith('/'))
async def setting_list_input(message: Message, service: OrganService):
    await service.list_input()

@organ_router.callback_query(OrganMembersContextPageCall.filter())
async def organ_members_context_page(callback: CallbackQuery, callback_data: OrganMembersContextPageCall, service: OrganService):
    await service.info_members(page=callback_data.page, context_ref=callback_data.context_ref)

@organ_router.callback_query(OrganListContextPageCall.filter())
async def organ_list_context_page(callback: CallbackQuery, callback_data: OrganListContextPageCall, service: OrganService):
    await service.list_context_page(callback_data.page, callback_data.context_ref)


@organ_router.callback_query(RecruitCall.filter())
async def recruit_callback(callback: CallbackQuery, callback_data: RecruitCall, service: OrganService, state: FSMContext):
    async with form_isolation.lock(state.key):
        await recruit_dispatch(service, callback_data)


@organ_router.message(OrganState.recruit_search, F.text, ~F.text.startswith('/'))
@flags.is_message_delete(False)
async def recruit_search_message(message: Message, service: OrganService, state: FSMContext):
    async with form_isolation.lock(state.key):
        if await service.fsm.is_prompt_reply(message):
            await recruit_search_input(service)


@organ_router.message(CommandStart(deep_link=True), F.chat.type == ChatType.PRIVATE, RecruitDeep.filter())
async def recruit_private(message: Message, service: OrganService, state: FSMContext, action: str, ref: str):
    if action in ('menu', 'org_menu', 'apply', 'invite'):
        async with form_isolation.lock(state.key):
            await recruit_dispatch(service, RecruitCall(tg_id=message.from_user.id, action=action, ref=ref))
