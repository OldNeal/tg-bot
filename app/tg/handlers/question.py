from app.command_metadata import COMMAND_METADATA
from telegram_click_aio.decorator import command
from aiogram import F, Router, flags
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from app.service.question import QuestionService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.args import Optionals
from app.tg.callback.base import MenuCall
from app.tg.callback.question import (
    ReceivedReportsCall,
    QuestionCreateCall,
    QuestionModerationCall,
    QuestionAutoCreateBlockCall,
    QuestionMenuCall,
    QuestionMineCall, QuestionRandomCall, QuestionStartCreateCall,
    QuestionRandomDifficultyCall,
    QuestionRandomFilterCall,
    QuestionStartJsonCreateCall, QuestionUserStatsCall, QuestionLimitsCall,
    QuestionLeaveQuizCall,
    QuestionLeaveQuizConfirmCall,
    QuestionEditCall,
    QuestionDeleteCall,
    QuestionEditDraftCall,
    QuestionPageCall,
    QuestionQuizAnswerCall,
    QuestionReportCall,
    QuestionSelectCall,
    PendingQuestionsPageCall,
    PendingAuthorsCall,
    PendingRandomCall,
    PendingModerationOpenCall,
    PendingOwnCall,
    PendingQuestionsRefreshCall,
)
from app.tg.deep.base import QuestionDeep
from app.tg.fsm.state import QuestionState
from app.tg.middlewares import ServiceMiddleware, PrivateChatMiddleware

question_router = Router()
question_router.message.middleware(ServiceMiddleware(QuestionService))
question_router.callback_query.middleware(ServiceMiddleware(QuestionService))

question_router.message.middleware(PrivateChatMiddleware())
question_router.callback_query.middleware(PrivateChatMiddleware())

@question_router.callback_query(MenuCall.filter(F.where == 'question'))
async def main_menu_call(
    callback: CallbackQuery,
    callback_data: MenuCall,
    service: QuestionService,
):
    await service.menu()

@question_router.message(CommandStart(deep_link=True), QuestionDeep.filter())
async def menu(message: Message, service: QuestionService, message_id: int | None = None, chat_id: int | None = None):
    await service.menu()
    if message_id and chat_id:
        await service.bot.delete_message(chat_id, message_id)

@question_router.message(Command('question'))
@command(
    name='question',
    description=COMMAND_METADATA['question']['description'],
    arguments=[Optionals.question_mode],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def question_command(
    message: Message,
    service: QuestionService,
    question_mode: str | None = None,
):
    if question_mode is None:
        await service.menu()
    elif question_mode == 'random':
        await service.random_question()
    elif question_mode == 'mine':
        await service.questions()
    elif question_mode == 'create':
        await service.start_create()
    elif question_mode == 'json':
        await service.start_json_create()
    elif question_mode == 'stats':
        await service.user_statistics()
    else:
        await service.invalid_subcommand(question_mode)


@question_router.message(Command('pending_questions'))
@command(
    name='pending_questions',
    description=COMMAND_METADATA['pending_questions']['description'],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def pending_questions_command(message: Message, service: QuestionService):
    await service.pending_questions()


@question_router.message(Command('my_pending_questions'))
@command(
    name='my_pending_questions',
    description=COMMAND_METADATA['my_pending_questions']['description'],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def my_pending_questions_command(message: Message, service: QuestionService):
    await service.pending_questions('mine')


@question_router.callback_query(PendingQuestionsRefreshCall.filter())
@question_router.callback_query(PendingQuestionsPageCall.filter())
async def pending_questions_refresh_call(
    callback: CallbackQuery,
    callback_data: PendingQuestionsRefreshCall,
    service: QuestionService,
):
    has_page = isinstance(callback_data, PendingQuestionsPageCall)
    page = callback_data.page if has_page else 0
    try:
        await service.pending_questions(callback_data.operation, page)
    except TelegramBadRequest as error:
        if 'message is not modified' not in error.message:
            raise
    if not has_page or callback_data.refresh:
        await callback.answer('Список обновлён')
    else:
        await callback.answer()


@question_router.callback_query(ReceivedReportsCall.filter())
async def received_reports_call(callback: CallbackQuery, callback_data: ReceivedReportsCall, service: QuestionService):
    await service.received_reports(callback_data.page, callback_data.message_id)
    await callback.answer()


@question_router.callback_query(PendingOwnCall.filter())
async def pending_own_call(callback: CallbackQuery, callback_data: PendingOwnCall, service: QuestionService):
    await service.pending_own_action(callback_data.action, callback_data.message_id, callback_data.page, callback_data.field)
    await callback.answer()


@question_router.callback_query(PendingModerationOpenCall.filter())
async def pending_moderation_open_call(callback: CallbackQuery, callback_data: PendingModerationOpenCall, service: QuestionService):
    await service.moderate(
        'open', str(callback_data.message_id), callback_data.tg_id,
        list_context=(callback_data.operation, callback_data.page, callback_data.tg_id if callback_data.filtered else 0),
    )
    await callback.answer()


@question_router.message(QuestionState.pending_edit, F.text, ~F.text.startswith('/'))
async def pending_own_input(message: Message, service: QuestionService):
    await service.pending_own_input()


@question_router.callback_query(PendingRandomCall.filter())
async def pending_random_call(callback: CallbackQuery, callback_data: PendingRandomCall, service: QuestionService):
    try:
        await service.pending_random(callback_data.operation, callback_data.author, callback_data.page)
    except TelegramBadRequest as error:
        if 'message is not modified' not in error.message:
            raise
    await callback.answer()


@question_router.callback_query(PendingAuthorsCall.filter())
async def pending_authors_call(callback: CallbackQuery, callback_data: PendingAuthorsCall, service: QuestionService):
    try:
        if callback_data.mode == 'questions':
            await service.pending_questions(callback_data.operation, callback_data.page, callback_data.author)
        else:
            await service.pending_authors(callback_data.operation, callback_data.page)
    except TelegramBadRequest as error:
        if 'message is not modified' not in error.message:
            raise
    await callback.answer()


@question_router.callback_query(QuestionMineCall.filter())
async def mine_call(callback: CallbackQuery, callback_data: QuestionMineCall, service: QuestionService):
    await service.questions(callback_data.page)

@question_router.callback_query(QuestionRandomCall.filter())
async def random_call(callback: CallbackQuery, callback_data: QuestionRandomCall, service: QuestionService):
    await service.random_question()


@question_router.callback_query(QuestionRandomFilterCall.filter())
async def random_filter_call(
    callback: CallbackQuery,
    callback_data: QuestionRandomFilterCall,
    service: QuestionService,
):
    if callback_data.action == 'next':
        await service.random_question()
    else:
        await service.menu()

@question_router.callback_query(QuestionRandomDifficultyCall.filter())
async def random_difficulty_call(
    callback: CallbackQuery,
    callback_data: QuestionRandomDifficultyCall,
    service: QuestionService,
):
    await service.random_question()

@question_router.callback_query(QuestionStartCreateCall.filter())
async def start_create_call(callback: CallbackQuery, callback_data: QuestionStartCreateCall, service: QuestionService):
    await service.start_create()

@question_router.callback_query(QuestionStartJsonCreateCall.filter())
async def start_json_create_call(callback: CallbackQuery, callback_data: QuestionStartJsonCreateCall, service: QuestionService):
    await service.start_json_create()

@question_router.callback_query(QuestionUserStatsCall.filter())
async def user_stats_call(callback: CallbackQuery, callback_data: QuestionUserStatsCall, service: QuestionService):
    await service.user_statistics()

@question_router.callback_query(QuestionLimitsCall.filter())
async def limits_call(callback: CallbackQuery, callback_data: QuestionLimitsCall, service: QuestionService):
    await service.limits()

@question_router.callback_query(QuestionLeaveQuizCall.filter())
async def leave_quiz_call(callback: CallbackQuery, callback_data: QuestionLeaveQuizCall, service: QuestionService):
    await service.confirm_leave_quiz()


@question_router.callback_query(QuestionLeaveQuizConfirmCall.filter())
async def leave_quiz_confirm_call(callback: CallbackQuery, callback_data: QuestionLeaveQuizConfirmCall, service: QuestionService):
    await service.confirm_leave_quiz(callback_data.confirm)


@question_router.callback_query(QuestionEditCall.filter())
async def edit_call(callback: CallbackQuery, callback_data: QuestionEditCall, service: QuestionService):
    if callback_data.action == 'open':
        await service.start_edit(callback_data.question_id)
    else:
        await service.edit_draft_action(callback_data.action, callback_data.field, callback_data.question_id)


@question_router.callback_query(QuestionDeleteCall.filter())
async def manage_question_call(callback: CallbackQuery, callback_data: QuestionDeleteCall, service: QuestionService):
    await service.manage_own_question(callback_data.question_id, callback_data.page, callback_data.action, callback_data.confirm)
    await callback.answer()


@question_router.callback_query(QuestionEditDraftCall.filter())
async def edit_draft_call(callback: CallbackQuery, callback_data: QuestionEditDraftCall, service: QuestionService):
    await service.edit_draft_action(callback_data.action, callback_data.field, edit_ref=callback_data.edit_ref)


@question_router.callback_query(QuestionMenuCall.filter())
async def menu_action_call(
    callback: CallbackQuery,
    callback_data: QuestionMenuCall,
    service: QuestionService,
):
    await service.menu(callback_data.action)


@question_router.callback_query(QuestionPageCall.filter())
async def page_call(
    callback: CallbackQuery,
    callback_data: QuestionPageCall,
    service: QuestionService,
):
    await service.questions(callback_data.page)


@question_router.callback_query(QuestionSelectCall.filter())
async def select_call(
    callback: CallbackQuery,
    callback_data: QuestionSelectCall,
    service: QuestionService,
):
    await service.open_question(
        callback_data.page,
        callback_data.index,
    )


@question_router.callback_query(QuestionQuizAnswerCall.filter())
async def quiz_answer_call(
    callback: CallbackQuery,
    callback_data: QuestionQuizAnswerCall,
    service: QuestionService,
):
    await service.submit_quiz_answer(
        callback_data.question_id,
        callback_data.answer_id,
    )


@question_router.callback_query(QuestionReportCall.filter())
async def report_call(callback: CallbackQuery, callback_data: QuestionReportCall, service: QuestionService):
    await service.report_action(callback_data.action, callback_data.result_id)
    await callback.answer()


@question_router.message(QuestionState.report, F.text, ~F.text.startswith('/'))
async def report_text(message: Message, service: QuestionService):
    await service.report_input()
    await service.bot.delete_message(message.chat.id, message.message_id)


@question_router.message(QuestionState.report_moderation_reason, F.text, ~F.text.startswith('/'))
async def report_moderation_reason(message: Message, service: QuestionService):
    await service.report_moderation_reason()


@question_router.callback_query(QuestionCreateCall.filter())
async def create_call(
    callback: CallbackQuery,
    callback_data: QuestionCreateCall,
    service: QuestionService,
):
    if callback_data.action == 'edit':
        await service.edit_create_field(callback_data.field)
    elif callback_data.action == 'similar':
        await service.similar_create()
    elif callback_data.action == 'submit':
        await service.submit_create(callback_data.is_anonim)
    elif callback_data.action == 'cancel':
        await service.cancel_create()
    else:
        await service.review_create()


@question_router.callback_query(QuestionModerationCall.filter())
async def moderation_call(
    callback: CallbackQuery,
    callback_data: QuestionModerationCall,
    service: QuestionService,
):
    await service.moderate(
        callback_data.action,
        callback_data.field,
        callback_data.tg_id,
    )


@question_router.callback_query(QuestionAutoCreateBlockCall.filter())
async def auto_create_block_call(callback: CallbackQuery, callback_data: QuestionAutoCreateBlockCall, service: QuestionService):
    if callback.from_user.id != service.settings.owner:
        return await callback.answer('Управлять автосозданием может только владелец.', show_alert=True)
    if not callback.message or callback.message.chat.id != service.settings.question_moderation_chat_id:
        return await callback.answer('Кнопка доступна только в чате модерации.', show_alert=True)
    await service.store.question.set_auto_create_blocked(callback_data.tg_id, callback_data.blocked)
    await callback.message.edit_reply_markup(reply_markup=service.ikb_class(callback_data.tg_id).auto_create_block(
        callback_data.tg_id, callback_data.blocked,
    ))
    await callback.answer('Автосоздание заблокировано.' if callback_data.blocked else 'Автосоздание разблокировано.')


@question_router.message(QuestionState.create, F.text, ~F.text.startswith('/'))
async def create_text(message: Message, service: QuestionService):
    await service.create_input()
    await service.bot.delete_message(message.chat.id, message.message_id)

@question_router.message(QuestionState.edit, F.text, ~F.text.startswith('/'))
async def edit_text(message: Message, service: QuestionService):
    await service.edit_input()
    await service.bot.delete_message(message.chat.id, message.message_id)


@question_router.message(QuestionState.json_create, F.text, ~F.text.startswith('/'))
async def create_json_text(message: Message, service: QuestionService):
    await service.create_json_input()


@question_router.message(QuestionState.json_create, F.document)
async def create_json_document(message: Message, service: QuestionService):
    await service.create_json_document()


@question_router.message(QuestionState.moderation_edit, F.text, ~F.text.startswith('/'))
async def moderation_edit_text(message: Message, service: QuestionService):
    msg0 = await service.fsm.get_message()
    await service.moderation_edit_input()
    await service.bot.delete_message(*msg0)

@question_router.message(QuestionState.moderation_reason, F.text, ~F.text.startswith('/'))
async def moderation_reason_text(message: Message, service: QuestionService):
    msg0 = await service.fsm.get_message()
    await service.moderation_rejection_reason()
    await service.bot.delete_message(*msg0)
