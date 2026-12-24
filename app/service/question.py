import json
import html
import random
import re
from io import BytesIO
from secrets import token_hex
from datetime import datetime, timedelta, timezone
from functools import wraps
from apscheduler.jobstores.base import JobLookupError

from config import scheduler
from aiogram.enums import ChatMemberStatus, ChatType
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest, TelegramForbiddenError
from pydantic import ValidationError
from app.service.base import BaseService, AnswerBody, Answer
from app.logic.question import QuestionLogic
from app.tg.text.question import QuestionText
from app.tg.buttons.question import QuestionIKB
from app.tg.callback.question import PendingAuthorsCall, PendingQuestionsPageCall, PendingRandomCall, moderation_author_id
from aiogram.types import InlineKeyboardButton
from app.tg.args.func import parse_positive_duration
from app.tg.fsm.state import QuestionState
from app.tg.fsm.utils import QuestionFSM
from app.exception.base import CoreError, CoreTimeoutError
from app.exception.question import (
    AnswerCorrectError,
    AnswerInCorrectError,
    QuestionBodyError,
    QuestionModerationPermissionError,
    QuestionModerationReasonError,
    QuestionModerationRequestError,
    QuestionPrivateChatError,
    QuestionReportExpiredError,
    QuestionReportMutedError,
    QuestionReportMuteDurationError,
    QuestionReportMuteInputError,
    QuestionReportReasonError,
)
from app.validate.core import Question, QueryQuestionCreate, QueryQuestionUpdate, QuestionCreate, QuestionUpdate, QuestionAnswerUpdate

ANSWER_QUESTION_TIME_LIMIT_MIN = 1
REPORT_MODERATOR_MUTE_LIMIT = 5 * 3600
PENDING_QUESTIONS_PAGE_SIZE = 10
QUESTION_JSON_FILE_LIMIT = 2 * 1024 * 1024

def moderation_lock(source):
    def decorate(function):
        @wraps(function)
        async def wrapped(self, *args, **kwargs):
            if source == 'callback':
                message_id = self.message.message_id
                field = args[1] if len(args) > 1 else kwargs.get('field', '')
                target = field.split(',')[0]
                if target.lstrip('-').isdigit() and args[0] != 'batch':
                    message_id = int(target)
            elif source == 'author':
                message_id = args[1] if len(args) > 1 else kwargs['message_id']
            else:
                message_id = await self.fsm.get_value(source)
            if not message_id:
                raise QuestionModerationRequestError()
            lock = self.store.question.client.lock(
                f'question_moderation_lock:{self.settings.question_moderation_chat_id}:{message_id}',
                timeout=300, blocking_timeout=5,
            )
            if not await lock.acquire():
                raise QuestionModerationRequestError()
            try:
                return await function(self, *args, **kwargs)
            finally:
                await lock.release()
        return wrapped
    return decorate


class QuestionService(BaseService):
    logic_class: type[QuestionLogic] = QuestionLogic
    logic: QuestionLogic
    text_class: type[QuestionText] = QuestionText
    text: type[QuestionText]
    ikb_class: type[QuestionIKB] = QuestionIKB
    IKB: QuestionIKB
    fsm_class: type[QuestionFSM] = QuestionFSM
    fsm: QuestionFSM

    async def answer_question_step(self, bodies: list[AnswerBody]):
        previous = await self.fsm.get_message()
        messages = await self.answer(bodies)
        current = messages[-1]
        await self.fsm.save_message(current.chat.id, current.message_id)
        if not self.callback and all(previous) and previous != (current.chat.id, current.message_id):
            try:
                await self.bot.delete_message(*previous)
            except TelegramBadRequest as error:
                if 'message to delete not found' not in error.message.lower():
                    raise
        return messages

    async def require_private_chat(self):
        if self.chat.type != ChatType.PRIVATE:
            raise QuestionPrivateChatError()

    async def require_moderator(self):
        if self.chat.id != self.settings.question_moderation_chat_id:
            raise QuestionModerationPermissionError()
        member = await self.bot.get_chat_member(
            chat_id=self.settings.question_moderation_chat_id,
            user_id=self.tg_id,
        )
        if member.status not in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR):
            raise QuestionModerationPermissionError()

    @property
    def question_create_namespace(self):
        return self.settings.question_create_redis_key or 'question_moderation'

    @property
    def question_update_namespace(self):
        return self.settings.question_update_redis_key or 'question_update_moderation'

    @property
    def question_report_namespace(self):
        return self.settings.question_report_redis_key or 'question_report_moderation'

    @property
    def moderation_namespaces(self) -> dict[str, str]:
        return {
            'create': self.question_create_namespace,
            'update': self.question_update_namespace,
            'report': self.question_report_namespace,
        }

    def namespaces_for(self, operation: str = '') -> tuple[str, ...]:
        namespaces = self.moderation_namespaces
        if operation in ('', 'mine'):
            return tuple(namespaces.values())
        return (namespaces[operation],)

    @property
    def question_moderation_topic_id(self):
        return self.settings.question_create_topic_id

    async def pending_questions(self, operation: str = '', page: int = 0, author: int = 0):
        if operation in ('mine', 'mine_reports'):
            await self.require_private_chat()
        else:
            await self.require_moderator()
        if not operation:
            topic_id = self.message.message_thread_id
            if topic_id and topic_id == self.settings.question_create_topic_id:
                operation = 'create'
            elif topic_id and topic_id == self.settings.question_update_topic_id:
                operation = 'update'
            elif topic_id and topic_id == self.settings.question_report_topic_id:
                operation = 'report'
        if operation not in ('create', 'update', 'report', 'mine', 'mine_reports'):
            return await self.answer([
                AnswerBody(
                    text=self.text.pending_questions_menu(),
                    reply_markup=self.IKB.new.pending_questions_refresh(),
                )
            ])
        payloads = await self.store.question.pending_moderation(
            self.settings.question_moderation_chat_id,
            ((self.question_create_namespace, self.question_update_namespace) if operation == 'mine'
             else self.namespaces_for('report' if operation == 'mine_reports' else operation)),
            author_tg_id=self.tg_id if operation in ('mine', 'mine_reports') else (author or None),
        )
        if operation not in ('mine', 'mine_reports') and author:
            payloads = [payload for payload in payloads if moderation_author_id(payload) == author]
        total = len(payloads)
        page_count = max(1, (total + PENDING_QUESTIONS_PAGE_SIZE - 1) // PENDING_QUESTIONS_PAGE_SIZE)
        page = min(max(page, 0), page_count - 1)
        start = page * PENDING_QUESTIONS_PAGE_SIZE
        return await self.answer([
            AnswerBody(
                text=self.text.pending_questions(
                    payloads[start:start + PENDING_QUESTIONS_PAGE_SIZE],
                    self.settings.question_moderation_chat_id,
                    operation,
                    total=total,
                    start=start,
                    page=page,
                    page_count=page_count,
                    author=author,
                ),
                reply_markup=self.IKB.new.pending_questions_refresh(operation, page, page_count, author, payloads[start:start + PENDING_QUESTIONS_PAGE_SIZE]),
            )
        ])

    async def received_reports(self, page: int = 0, message_id: int = 0):
        await self.require_private_chat()
        reports = await self.store.question.approved_reports(
            self.question_report_namespace, self.settings.question_moderation_chat_id)
        authors = {}
        own = []
        for payload in reports:
            question_id = int(payload['question_id'])
            if payload.get('question_author_user_id') is not None:
                author_id = int(payload['question_author_user_id'])
            else:
                if question_id not in authors:
                    try:
                        authors[question_id] = (await self.logic.author(question_id)).author_user_id
                    except (CoreError, CoreTimeoutError) as error:
                        self.botlog.logger.warning(error)
                        authors[question_id] = None
                author_id = authors[question_id]
            if author_id == self.user_id:
                own.append(payload)
        page_count = max(1, (len(own) + PENDING_QUESTIONS_PAGE_SIZE - 1) // PENDING_QUESTIONS_PAGE_SIZE)
        page = min(max(page, 0), page_count - 1)
        if message_id:
            payload = next((item for item in own if int(item['moderation_message_id']) == message_id), None)
            if payload is None:
                raise QuestionModerationRequestError()
            text = self.text.report_author_notification(payload)
            markup = self.IKB.new.received_reports([], page, page_count, detail=True)
        else:
            start = page * PENDING_QUESTIONS_PAGE_SIZE
            text = self.text.received_reports(len(own), page, page_count)
            markup = self.IKB.new.received_reports(own[start:start + PENDING_QUESTIONS_PAGE_SIZE], page, page_count)
        return await self.answer([AnswerBody(text=text, reply_markup=markup)])

    async def load_pending(self, author_id: int, message_id: int):
        raw = await self.store.question.get_moderation(
            self.settings.question_moderation_chat_id, author_id, message_id,
            self.namespaces_for(),
        )
        try:
            payload = json.loads(raw)
            if (int(payload['author_tg_id']) != author_id
                or int(payload['moderation_message_id']) != message_id
                or payload.get('status', 'pending') != 'pending'):
                raise ValueError()
            if payload.get('operation') == 'report':
                Question.model_validate(payload['question'])
            else:
                QueryQuestionCreate.model_validate(payload['request'])
        except (TypeError, ValueError, KeyError):
            raise QuestionModerationRequestError()
        return payload

    async def save_pending_change(self, payload: dict):
        namespace = self.moderation_namespaces[payload.get('operation', 'create')]
        await self.store.question.save_moderation(namespace, self.settings.question_moderation_chat_id, payload, self.settings.data_ttl)
        if int(payload['moderation_message_id']) < 0:
            return
        try:
            await self.bot.edit_message_text(
                text=(self.text.moderation_notification(payload) if payload.get('status', 'pending') == 'pending' else self.text.moderation_payload(payload)),
                chat_id=self.settings.question_moderation_chat_id,
                message_id=int(payload['moderation_message_id']),
                reply_markup=(self.IKB.new.moderation_notification(moderation_author_id(payload))
                              if payload.get('status', 'pending') == 'pending' else None),
            )
        except TelegramBadRequest as error:
            if not any(value in error.message.lower() for value in ('message is not modified', 'message to edit not found')):
                raise

    @moderation_lock('author')
    async def pending_own_action(self, action: str, message_id: int, page: int = 0, field: str = ''):
        await self.require_private_chat()
        payload = await self.load_pending(self.tg_id, message_id)
        if action == 'resend':
            if payload.get('operation', 'create') not in ('create', 'update'):
                raise QuestionModerationRequestError()
            return await self.resend_pending_question(payload, page)
        if action == 'withdraw':
            payload['status'] = 'withdrawn'
            await self.save_pending_change(payload)
            await self.fsm.set_state()
            return await self.pending_questions('mine_reports' if payload.get('operation') == 'report' else 'mine', page)
        if action == 'field':
            if payload.get('operation') == 'report':
                if field != 'report_reason':
                    raise QuestionModerationRequestError()
                await self.fsm.update_data(pending_message_id=message_id, pending_page=page, pending_field=field)
                await self.fsm.set_state(QuestionState.pending_edit)
                return await self.answer_question_step([AnswerBody(
                    text=self.text.report_prompt(Question.model_validate(payload['question'])),
                    reply_markup=self.IKB.new.pending_own(message_id, page, prompt=True, report=True),
                )])
            if field not in ('body', 'description', 'tags', 'correct_answers', 'incorrect_answers'):
                raise QuestionModerationRequestError()
            await self.fsm.update_data(pending_message_id=message_id, pending_page=page, pending_field=field)
            await self.fsm.set_state(QuestionState.pending_edit)
            return await self.answer_question_step([AnswerBody(
                text=self.text.create_prompt(field, payload['request']['question'].get(field)),
                reply_markup=self.IKB.new.pending_own(message_id, page, prompt=True),
            )])
        if action not in ('open', 'confirm'):
            raise QuestionModerationRequestError()
        await self.fsm.set_state()
        text = self.text.moderation_payload(payload)
        if action == 'confirm':
            text += self.text.html.separator(n=2) + 'Отозвать эту заявку?'
        return await self.answer_question_step([AnswerBody(
            text=text, reply_markup=self.IKB.new.pending_own(message_id, page, confirm=action == 'confirm', report=payload.get('operation') == 'report'),
        )])

    async def resend_pending_question(self, payload: dict, page: int):
        operation = payload.get('operation', 'create')
        if operation == 'create' and await self.can_publish_without_moderation():
            matches = (await self.logic.similar(payload['request']['question']['body'])).questions
            if self.tg_id != self.settings.owner and any(match.similarity >= 0.9 for match in matches):
                return await self.answer_question_step([AnswerBody(
                    text=self.text.json_create_error('Найден существующий вопрос со сходством 90% или выше. Измените вопрос перед публикацией.'),
                    reply_markup=self.IKB.new.pending_own(int(payload['moderation_message_id']), page),
                )])
            created = await self.publish_without_moderation(payload)
            payload.update(status='approved', question_id=created.question.question_id)
            await self.save_pending_change(payload)
            if payload.get('batch_message_id'):
                try:
                    await self.bot.edit_message_reply_markup(
                        chat_id=self.settings.question_moderation_chat_id,
                        message_id=payload['batch_message_id'],
                        reply_markup=await self.moderation_batch_keyboard(self.tg_id, payload['batch_message_id'], payload['batch_count']),
                    )
                except TelegramAPIError as error:
                    self.botlog.logger.warning(error)
            await self.fsm.set_state()
            return await self.answer_question_step([AnswerBody(
                text=self.text.moderation_author_approved(payload['request']['question']['body'], created.activity_points),
                reply_markup=self.IKB.new.menu(),
            )])
        topic_id = self.settings.question_update_topic_id if operation == 'update' else self.settings.question_create_topic_id
        new_payload = {key: value for key, value in payload.items()
                       if key not in ('moderation_message_id', 'batch_message_id', 'batch_index', 'batch_count')}
        [message] = await self.text_broadcast([Answer(
            chat_tg_id=self.settings.question_moderation_chat_id,
            message_thread_id=topic_id,
            text=self.text.moderation_notification(new_payload),
            reply_markup=self.IKB.new.moderation_notification(moderation_author_id(new_payload)),
            auto_delete=False,
        )], bot=self.bot)
        new_payload['moderation_message_id'] = message.message_id
        old_payload = {**payload, 'status': 'resent'}
        try:
            await self.store.question.replace_pending_moderation(
                self.moderation_namespaces[operation], self.settings.question_moderation_chat_id,
                old_payload, new_payload,
            )
        except Exception:
            try:
                await self.bot.delete_message(self.settings.question_moderation_chat_id, message.message_id)
            except TelegramAPIError as error:
                self.botlog.logger.warning(error)
            raise
        try:
            if payload.get('batch_message_id'):
                batch_id = payload['batch_message_id']
                await self.bot.edit_message_reply_markup(
                    chat_id=self.settings.question_moderation_chat_id, message_id=batch_id,
                    reply_markup=await self.moderation_batch_keyboard(self.tg_id, batch_id, payload['batch_count']),
                )
            else:
                await self.bot.edit_message_text(
                    chat_id=self.settings.question_moderation_chat_id,
                    message_id=int(payload['moderation_message_id']),
                    text=self.text.moderation_payload(old_payload), reply_markup=None,
                )
        except TelegramAPIError as error:
            self.botlog.logger.warning(error)
        await self.fsm.set_state()
        return await self.answer_question_step([AnswerBody(
            text=self.text.moderation_payload(new_payload) + self.text.html.separator(n=2) + self.text.pending_resent(),
            reply_markup=self.IKB.new.pending_own(message.message_id, page),
        )])

    @moderation_lock('pending_message_id')
    async def pending_own_input(self):
        await self.require_private_chat()
        message_id = await self.fsm.get_value('pending_message_id')
        page = await self.fsm.get_value('pending_page', 0)
        field = await self.fsm.get_value('pending_field')
        payload = await self.load_pending(self.tg_id, message_id)
        value = (self.message.text or '').strip()
        if payload.get('operation') == 'report':
            if field != 'report_reason':
                raise QuestionModerationRequestError()
            if not 1 <= len(value) <= 500:
                raise QuestionReportReasonError()
            payload['report_reason'] = value
            await self.save_pending_change(payload)
            await self.fsm.set_state()
            return await self.answer_question_step([AnswerBody(text=self.text.report_payload(payload),
                reply_markup=self.IKB.new.pending_own(message_id, page, report=True))])
        if field == 'body':
            if not value:
                raise QuestionBodyError()
            updated = value
        elif field == 'description':
            updated = None if value == '-' else value
        elif field == 'tags':
            updated = [] if value in ('', '-') else [line.strip() for line in value.splitlines() if line.strip()]
        elif field in ('correct_answers', 'incorrect_answers'):
            updated = [line.strip() for line in value.splitlines() if line.strip()]
            if field == 'correct_answers' and not updated:
                raise AnswerCorrectError()
            if field == 'incorrect_answers' and len(updated) < 3:
                raise AnswerInCorrectError()
            if payload.get('operation') == 'update':
                ids = payload.setdefault('answer_ids', {})
                ids[field] = ids.get(field, [])[:len(updated)]
        else:
            raise QuestionModerationRequestError()
        request = QueryQuestionCreate.model_validate(payload['request'])
        question = request.question.model_copy(update={field: updated})
        payload['request'] = request.model_copy(update={'question': question}).model_dump(mode='json', exclude_unset=True)
        await self.save_pending_change(payload)
        await self.fsm.set_state()
        return await self.answer_question_step([AnswerBody(
            text=self.text.moderation_payload(payload), reply_markup=self.IKB.new.pending_own(message_id, page),
        )])

    async def pending_random(self, operation: str = '', author: int = 0, page: int = 0):
        await self.require_moderator()
        if operation not in ('', 'create', 'update', 'report'):
            raise QuestionModerationRequestError()
        payloads = await self.store.question.pending_moderation(
            self.settings.question_moderation_chat_id, self.namespaces_for(operation), author_tg_id=author or None,
        )
        if author:
            payloads = [payload for payload in payloads if moderation_author_id(payload) == author]
        if not payloads:
            return await self.answer([AnswerBody(
                text=self.text.pending_random_empty(),
                reply_markup=self.IKB.new.pending_random(operation, author, page),
            )])
        payload = random.choice(payloads)
        return await self.moderate(
            'open', str(payload['moderation_message_id']), moderation_author_id(payload),
            list_context=(operation, page, author), random_context=True,
        )

    async def pending_authors(self, operation: str, page: int = 0):
        await self.require_moderator()
        if operation not in ('create', 'update', 'report'):
            return await self.pending_questions()
        namespace = self.moderation_namespaces[operation]
        payloads = await self.store.question.pending_moderation(
            self.settings.question_moderation_chat_id, (namespace,),
        )
        authors = {}
        for payload in payloads:
            try:
                author_id = moderation_author_id(payload)
                if author_id == 0:
                    continue
                name = str(payload.get('author_name') or f'ID {author_id}')
            except (KeyError, TypeError, ValueError):
                continue
            previous = authors.get(author_id, (name, 0))
            authors[author_id] = (name, previous[1] + 1)
        entries = sorted(((key, name, count) for key, (name, count) in authors.items()),
                         key=lambda item: (item[1].casefold(), item[0]))
        page_count = max(1, (len(entries) + PENDING_QUESTIONS_PAGE_SIZE - 1) // PENDING_QUESTIONS_PAGE_SIZE)
        page = min(max(page, 0), page_count - 1)
        start = page * PENDING_QUESTIONS_PAGE_SIZE
        return await self.answer([AnswerBody(
            text=self.text.pending_authors(len(entries), page, page_count),
            reply_markup=self.IKB.new.pending_authors(operation, entries[start:start + PENDING_QUESTIONS_PAGE_SIZE], page, page_count),
        )])

    async def moderation_payload(self, author_tg_id: int, target: int):
        try:
            payload_text = await self.store.question.get_moderation(
                self.settings.question_moderation_chat_id,
                author_tg_id,
                target,
                (self.question_create_namespace, self.question_update_namespace),
            )
            if payload_text is None:
                raise QuestionModerationRequestError()
            payload = json.loads(payload_text)
            request = QueryQuestionCreate.model_validate(payload['request'])
            stored_author_tg_id = int(payload['author_tg_id'])
            moderation_message_id = int(payload['moderation_message_id'])
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            raise QuestionModerationRequestError()
        if (
            payload.get('status', 'pending') != 'pending'
            or stored_author_tg_id != author_tg_id
            or moderation_message_id != target
            or request.purpose_user_id is None
        ):
            raise QuestionModerationRequestError()
        return payload, request, stored_author_tg_id

    async def moderation_batch_keyboard(self, author: int, message_id: int, count: int, page: int = 0):
        payloads = await self.store.question.pending_moderation(
            self.settings.question_moderation_chat_id,
            (self.question_create_namespace, self.question_update_namespace),
            author_tg_id=author,
        )
        pending = {int(item['batch_index']) for item in payloads
                   if item.get('batch_message_id') == message_id and item.get('batch_index')}
        return self.IKB.new.moderation_batch(author, message_id, count, page, pending)

    @staticmethod
    def moderation_notification_view(payload: dict, view_id: int) -> bool:
        return view_id in (int(payload['moderation_message_id']), payload.get('batch_message_id'))

    async def update_moderation_message(self, payload: dict):
        namespace = self.moderation_namespaces[payload.get('operation', 'create')]
        await self.store.question.save_moderation(namespace, self.settings.question_moderation_chat_id, payload, self.settings.data_ttl)
        await self.bot.edit_message_text(
            text=self.text.moderation_payload(payload),
            chat_id=self.chat.id,
            message_id=self.message.message_id,
            reply_markup=(
                self.IKB.moderation_request(
                    int(payload['author_tg_id']),
                    self.tg_id,
                    payload.get('operation', 'create'),
                    show_collapse=self.moderation_notification_view(payload, self.message.message_id),
                )
                if payload.get('status', 'pending') == 'pending'
                else (await self.moderation_batch_keyboard(int(payload['author_tg_id']), payload['batch_message_id'], payload['batch_count']) if payload.get('batch_message_id') else None)
            ),
        )

    async def clear_moderation_state(self):
        for key in (
            'moderation_payload',
            'moderation_field',
            'moderation_message_id',
            'moderation_chat_id',
            'moderation_prompt_id',
            'moderation_view_id',
            'report_moderation_action',
            'report_moderation_thread_id',
        ):
            await self.fsm.remove_value(key)
        await self.fsm.set_state()

    async def clear_quiz(self):
        job_id = await self.fsm.get_value('quiz_job_id')
        question_id = await self.fsm.get_value('quiz_question_id')
        if job_id:
            try:
                scheduler.remove_job(job_id)
            except JobLookupError:
                pass
        if question_id:
            await self.store.question.delete_active_quiz(self.tg_id, question_id)
        for key in (
            'quiz_question_id',
            'quiz_correct_answer_id',
            'quiz_correct_answer_body',
            'quiz_answer_ids',
            'quiz_answers',
            'quiz_job_id',
            'quiz_message_id',
        ):
            await self.fsm.remove_value(key)

    async def quiz_timeout(
        self,
        tg_id: int,
        chat_id: int,
        question_id: int,
        message_id: int,
    ):
        answer = await self.logic.answer_incorrect(question_id)
        result_text = self.text.quiz_timeout(answer)
        await self.remember_quiz_result(message_id, answer, result_text)
        try:
            return await self.text_broadcast([
                Answer(
                    text=result_text,
                    reply_markup=self.IKB.new.quiz_result(message_id),
                    edit_message=True,
                    chat_tg_id=chat_id,
                    message_id=message_id,
                    user_tg_id=tg_id,
                )
            ], bot=self.bot)
        except Exception as e:
            self.botlog.logger.warning(e)
        finally:
            await self.clear_quiz()

    async def confirm_leave_quiz(self, confirm: bool | None = None):
        if not self.message or not self.message.reply_markup:
            return await self.callback.answer()
        if await self.fsm.get_value('quiz_message_id') != self.message.message_id:
            return await self.callback.answer(self.text.quiz_already_closed())
        if confirm is True:
            return await self.leave_quiz()
        await self.message.edit_reply_markup(
            reply_markup=self.IKB.quiz_leave_confirmation(
                self.message.reply_markup, confirming=confirm is None,
            ),
        )
        return await self.callback.answer(self.text.leave_quiz_warning() if confirm is None else None)

    async def leave_quiz(self):
        question_id = await self.fsm.get_value('quiz_question_id')
        answer = await self.logic.answer_incorrect(question_id) if question_id else None
        await self.clear_quiz()
        result_text = self.text.leave_quiz(answer)
        result_id = self.message.message_id if answer else None
        if answer:
            await self.remember_quiz_result(result_id, answer, result_text)
        return await self.answer([AnswerBody(text=result_text, reply_markup=self.IKB.quiz_result(result_id))])

    async def menu(self, section: str = 'menu'):
        if section not in ('menu', 'questions', 'reports'):
            section = 'menu'
        await self.clear_quiz()
        await self.fsm.set_state()
        keyboard = {
            'menu': self.IKB.menu,
            'questions': self.IKB.questions_menu,
            'reports': self.IKB.reports_menu,
        }[section]
        return await self.answer([
            AnswerBody(
                text=self.text.menu(section),
                reply_markup=keyboard(),
            )
        ])

    async def random_question(self):
        await self.require_private_chat()
        await self.clear_quiz()
        await self.fsm.set_state()
        player_rating = (await self.logic.user_statistics()).rating
        data = await self.logic.random_question()
        question = data.question
        answers = list(question.answers)
        random.shuffle(answers)
        result = await self.answer([
            AnswerBody(
                text=self.text.quiz(question, answers, ANSWER_QUESTION_TIME_LIMIT_MIN, player_rating=player_rating),
                data=data,
                reply_markup=self.IKB.quiz(question.question_id, answers),
                edit_message=False
            )
        ])
        message_id = result[0].message_id if result else self.message.message_id
        await self.fsm.update_data(
            quiz_question_id=question.question_id,
            quiz_message_id=message_id,
        )
        job_id = f'quiz:{self.tg_id}:{question.question_id}:{message_id}'
        await self.fsm.update_data(quiz_job_id=job_id)
        scheduler.add_job(
            self.quiz_timeout,
            trigger='date',
            run_date=datetime.now(timezone.utc) + timedelta(minutes=ANSWER_QUESTION_TIME_LIMIT_MIN),
            args=[self.tg_id, self.chat.id, question.question_id, message_id],
            id=job_id,
            replace_existing=True,
        )
        if self.callback:
            await self.delete_callback_message()
        return result

    async def submit_quiz_answer(self, question_id: int, answer_id: int):
        await self.require_private_chat()
        await self.clear_quiz()
        answer = await self.logic.answer(question_id, answer_id)
        result_id = self.message.message_id
        result_text = self.text.quiz_result(answer)
        await self.remember_quiz_result(result_id, answer, result_text)
        return await self.answer([AnswerBody(text=result_text, reply_markup=self.IKB.quiz_result(result_id))])

    async def remember_quiz_result(self, result_id: int, answer, result_text: str):
        await self.store.question.save_quiz_result(self.tg_id, result_id, {
            'question': answer.question.model_dump(mode='json'),
            'result_text': str(result_text),
            'answer_id': answer.answer_id,
        }, self.settings.data_ttl)

    async def require_report_allowed(self):
        mute = await self.store.question.get_report_mute(self.user_id)
        if mute is not None:
            remaining = max(1, int(mute['expires_at'] - datetime.now(timezone.utc).timestamp()))
            raise QuestionReportMutedError(duration=str(self.text.format_duration(remaining)), reason=mute['reason'])

    async def report_action(self, action: str, result_id: int):
        await self.require_private_chat()
        async with self.store.question.client.lock(f'question_report_lock:{self.tg_id}:{result_id}', timeout=60, blocking_timeout=5):
            result = await self.store.question.get_quiz_result(self.tg_id, result_id)
            if not result:
                raise QuestionReportExpiredError()
            question = Question.model_validate(result['question'])
            if action == 'open':
                await self.require_report_allowed()
                if self.message.message_id != result_id:
                    raise QuestionReportExpiredError()
                await self.fsm.update_data(report_result_id=result_id, report_reason=None)
            elif (await self.fsm.get_state() != QuestionState.report.state
                  or await self.fsm.get_value('report_result_id') != result_id
                  or (await self.fsm.get_message())[1] != self.message.message_id):
                raise QuestionReportExpiredError()
            if action in ('open', 'edit'):
                await self.fsm.update_data(report_reason=None)
                await self.fsm.set_state(QuestionState.report)
                return await self.answer_question_step([AnswerBody(
                    text=self.text.report_prompt(question), reply_markup=self.IKB.new.report_prompt(result_id),
                )])
            if action in ('submit', 'submit_anon'):
                reason = await self.fsm.get_value('report_reason')
                if not reason:
                    raise QuestionReportReasonError()
                async with self.store.question.client.lock(f'question_report_mute_lock:{self.user_id}', timeout=60, blocking_timeout=5):
                    await self.require_report_allowed()
                    await self.send_to_moderation({
                        'operation': 'report', 'question': result['question'],
                        'question_id': question.question_id, 'answer_id': result['answer_id'],
                        'report_reason': reason, 'author_tg_id': self.tg_id, 'author_user_id': self.user_id,
                        'author_name': self.user.full_name if action == 'submit' else None,
                        'is_anonim': action == 'submit_anon', 'status': 'pending',
                    }, result_id=result_id)
            elif action != 'cancel':
                raise QuestionModerationRequestError()
            await self.fsm.set_state()
            await self.fsm.remove_value('report_result_id')
            await self.fsm.remove_value('report_reason')
            await self.fsm.remove_message()
            text = result['result_text']
            if action in ('submit', 'submit_anon'):
                text += '\n\n' + self.text.report_sent()
            # Text input creates a new review message, so a cancelled report must bind to that message.
            if action == 'cancel' and self.message.message_id != result_id:
                new_id = self.message.message_id
                await self.store.question.save_quiz_result(self.tg_id, new_id, result, self.settings.data_ttl)
                await self.store.question.delete_quiz_result(self.tg_id, result_id)
                result_id = new_id
            return await self.answer([AnswerBody(text=text, reply_markup=self.IKB.new.quiz_result(result_id if action == 'cancel' else None))])

    async def report_input(self):
        await self.require_private_chat()
        result_id = await self.fsm.get_value('report_result_id')
        if not result_id:
            raise QuestionReportExpiredError()
        async with self.store.question.client.lock(f'question_report_lock:{self.tg_id}:{result_id}', timeout=60, blocking_timeout=5):
            result = await self.store.question.get_quiz_result(self.tg_id, result_id)
            if (not result or await self.fsm.get_state() != QuestionState.report.state
                    or await self.fsm.get_value('report_result_id') != result_id):
                raise QuestionReportExpiredError()
            reason = (self.message.text or '').strip()
            if not 1 <= len(reason) <= 500:
                raise QuestionReportReasonError()
            await self.fsm.update_data(report_reason=reason)
            return await self.answer_question_step([AnswerBody(
                text=self.text.report_review(Question.model_validate(result['question']), reason),
                reply_markup=self.IKB.new.report_prompt(result_id, review=True),
            )])

    async def invalid_subcommand(self, subcommand: str):
        return await self.answer([
            AnswerBody(
                text=self.text.unknown_subcommand(subcommand),
                reply_markup=self.IKB.menu(),
            )
        ])

    async def questions(self, page: int = 0):
        await self.require_private_chat()
        await self.clear_quiz()
        data = await self.logic.mine(page)
        questions = data.questions
        if not questions:
            return await self.answer([
                AnswerBody(
                    text=self.text.empty(),
                    data=data,
                    reply_markup=self.IKB.back_to_menu(),
                )
            ])

        page_info = data.page
        current_page = page_info.number if page_info else page
        max_page = page_info.max if page_info else 1
        return await self.answer([
            AnswerBody(
                text=self.text.question_list(data.count, current_page, max_page),
                data=data,
                reply_markup=self.IKB.question_list(
                    questions,
                    current_page,
                    max_page,
                ),
            )
        ])

    async def open_question(self, page: int, index: int):
        await self.require_private_chat()
        await self.clear_quiz()
        data = await self.logic.mine(page)
        if index < 0 or index >= len(data.questions):
            return await self.questions(page)
        question = data.questions[index]
        statistics = await self.logic.statistics(question.question_id)
        return await self.answer([
            AnswerBody(
                text=self.text.question_card(question, statistics),
                data=statistics,
                reply_markup=self.IKB.question(question, page),
            )
        ])

    async def manage_own_question(self, question_id: int, page: int, action: str, confirm: bool):
        await self.require_private_chat()
        if action not in ('hide', 'show', 'delete'):
            raise QuestionModerationRequestError()
        data = await self.logic.mine(page)
        question = next((item for item in data.questions if item.question_id == question_id), None)
        if question is None:
            return await self.questions(page)
        if not confirm:
            verb = {'hide': 'Скрыть', 'show': 'Показать', 'delete': 'Удалить'}[action]
            return await self.answer([AnswerBody(text=f'{verb} этот вопрос?',
                reply_markup=self.IKB.question_manage_confirmation(question_id, page, action))])
        await self.logic.manage_question(question_id, action)
        return await self.questions(page)

    async def start_edit(self, question_id: int):
        await self.require_private_chat()
        data = await self.logic.mine(0)
        question = None
        max_page = data.page.max if data.page else 1
        for page in range(max_page):
            page_data = data if page == 0 else await self.logic.mine(page)
            question = next((item for item in page_data.questions if item.question_id == question_id), None)
            if question:
                break
        if question is None:
            return await self.questions()
        correct = [answer for answer in question.answers if answer.is_correct]
        incorrect = [answer for answer in question.answers if not answer.is_correct]
        values = {
            'body': question.body,
            'description': question.description,
            'correct_answers': [answer.body for answer in correct],
            'incorrect_answers': [answer.body for answer in incorrect],
            'answer_ids': {
                'correct_answers': [answer.answer_id for answer in correct],
                'incorrect_answers': [answer.answer_id for answer in incorrect],
            },
        }
        if 'tags' in question.model_fields_set:
            values['tags'] = question.tags or []
        await self.fsm.update_data(edit_question=values, edit_step='confirm', edit_id=question_id, edit_ref=token_hex(6))
        await self.fsm.set_state(QuestionState.edit)
        return await self.answer_question_step([AnswerBody(text=self.text.edit_confirmation(values), reply_markup=self.IKB.edit_confirmation(await self.edit_reference()))])

    async def edit_reference(self):
        ref = await self.fsm.get_value('edit_ref')
        if ref is None:
            ref = token_hex(6)
            await self.fsm.update_data(edit_ref=ref)
        return ref

    async def edit_draft_action(self, action: str, field: str = '', legacy_id: int | None = None, *, edit_ref: str | None = None):
        question_id = await self.fsm.get_value('edit_id')
        if (
            not question_id or await self.fsm.get_state() != QuestionState.edit.state
            or await self.fsm.get_message() != (self.chat.id, self.message.message_id)
            or (legacy_id is not None and legacy_id != question_id)
            or (edit_ref is not None and edit_ref != await self.fsm.get_value('edit_ref'))
        ):
            return await self.callback.answer('Редактирование устарело. Откройте вопрос заново.', show_alert=True)
        if action == 'field':
            return await self.edit_field(question_id, field)
        if action == 'submit':
            return await self.submit_edit(question_id)
        if action == 'review':
            return await self.edit_review(question_id)
        if action == 'cancel':
            return await self.cancel_edit()

    async def edit_field(self, question_id: int, field: str):
        values = await self.fsm.get_value('edit_question', {})
        if field not in ('body', 'description', 'tags', 'correct_answers', 'incorrect_answers') or not values:
            return await self.start_edit(question_id)
        await self.fsm.update_data(edit_step=field)
        step = {'correct_answers': 'correct', 'incorrect_answers': 'incorrect'}.get(field, field)
        return await self.answer_question_step([AnswerBody(text=self.text.create_prompt(step, values.get(field)), reply_markup=self.IKB.edit_prompt(await self.edit_reference(), True))])

    async def edit_review(self, question_id: int):
        values = await self.fsm.get_value('edit_question', {})
        if not values:
            return await self.start_edit(question_id)
        await self.fsm.update_data(edit_step='confirm')
        return await self.answer_question_step([AnswerBody(text=self.text.edit_confirmation(values), reply_markup=self.IKB.edit_confirmation(await self.edit_reference()))])

    async def edit_input(self):
        await self.require_private_chat()
        values = await self.fsm.get_value('edit_question', {})
        field = await self.fsm.get_value('edit_step')
        question_id = await self.fsm.get_value('edit_id')
        value = self.message.text or ''
        if not values or not question_id or field not in ('body', 'description', 'tags', 'correct_answers', 'incorrect_answers'):
            return await self.questions()
        if field == 'body':
            if not value.strip(): raise QuestionBodyError()
            values[field] = value.strip()
        elif field == 'description':
            values[field] = None if value.strip() == '-' else value.strip()
        elif field == 'tags':
            values[field] = [] if value.strip() in ('', '-') else [tag.strip() for tag in value.splitlines() if tag.strip()]
        else:
            answers = [line.strip() for line in value.splitlines() if line.strip()]
            if field == 'correct_answers' and not answers: raise AnswerCorrectError()
            if field == 'incorrect_answers' and len(answers) < 3: raise AnswerInCorrectError()
            values['answer_ids'][field] = values['answer_ids'][field][:len(answers)]
            values[field] = answers
        await self.fsm.update_data(edit_question=values, edit_step='confirm')
        return await self.edit_review(question_id)

    async def submit_edit(self, question_id: int):
        await self.require_private_chat()
        values = await self.fsm.get_value('edit_question', {})
        if not values:
            return await self.start_edit(question_id)
        author_id = self.user_id
        request = QueryQuestionCreate(
            request_id=self.logic.request_id,
            purpose_user_id=author_id,
            question=QuestionCreate.model_validate({
                'body': values['body'], 'description': values.get('description'),
                'correct_answers': values['correct_answers'], 'incorrect_answers': values['incorrect_answers'],
                **({'tags': values['tags']} if 'tags' in values else {}),
            }),
        )
        await self.send_to_moderation({
            'request': request.model_dump(mode='json', exclude_unset=True), 'operation': 'update',
            'question_id': question_id, 'answer_ids': values['answer_ids'],
            'author_tg_id': self.tg_id, 'author_name': self.user.full_name,
            'status': 'pending', 'is_anonim': False,
        })
        await self.fsm.set_state()
        for key in ('edit_question', 'edit_step', 'edit_id', 'edit_ref', 'chat_id', 'message_id'):
            await self.fsm.remove_value(key)
        return await self.answer([AnswerBody(text=self.text.sent_to_moderation(), reply_markup=self.IKB.menu())])

    async def cancel_edit(self):
        for key in ('edit_question', 'edit_step', 'edit_id', 'edit_ref', 'chat_id', 'message_id'):
            await self.fsm.remove_value(key)
        await self.fsm.set_state()
        return await self.menu()

    async def user_statistics(self):
        await self.require_private_chat()
        await self.clear_quiz()
        data = await self.logic.user_statistics()
        return await self.answer([
            AnswerBody(
                text=self.text.user_statistics(data),
                reply_markup=self.IKB.back_to_menu(),
            )
        ])

    async def limits(self):
        await self.require_private_chat()
        await self.clear_quiz()
        data = await self.logic.limits()
        return await self.answer([
            AnswerBody(
                text=self.text.limits(data),
                reply_markup=self.IKB.back_to_menu(),
            )
        ])

    async def start_create(self):
        await self.require_private_chat()
        await self.clear_quiz()
        await self.fsm.update_data(
            create_question={},
            create_step='body',
            create_editing=False,
        )
        await self.fsm.set_state(QuestionState.create)
        return await self.answer_question_step([
            AnswerBody(
                text=self.text.create_prompt('body'),
                reply_markup=self.IKB.create_edit_prompt(),
            )
        ])

    async def start_json_create(self):
        await self.require_private_chat()
        await self.clear_quiz()
        await self.fsm.set_state(QuestionState.json_create)
        return await self.answer([
            AnswerBody(
                text=self.text.json_create_prompt(),
                reply_markup=self.IKB.back_to_menu(),
            )
        ])

    async def create_json_document(self):
        await self.require_private_chat()
        document = self.message.document
        if document.file_size is not None and document.file_size > QUESTION_JSON_FILE_LIMIT:
            error = 'Файл слишком большой: максимальный размер — 2 МБ.'
        else:
            try:
                buffer = BytesIO()
                await self.bot.download(document, destination=buffer, timeout=30)
                content = buffer.getvalue()
                if len(content) > QUESTION_JSON_FILE_LIMIT:
                    error = 'Файл слишком большой: максимальный размер — 2 МБ.'
                else:
                    return await self.create_json_input(content.decode('utf-8-sig'))
            except UnicodeDecodeError:
                error = 'Не удалось прочитать файл. Сохраните его в кодировке UTF-8.'
            except (TelegramAPIError, TimeoutError, OSError):
                error = 'Не удалось скачать файл. Попробуйте отправить его ещё раз.'
        return await self.answer([AnswerBody(
            text=self.text.json_create_error(error), reply_markup=self.IKB.back_to_menu(),
        )])

    async def create_json_input(self, content: str | None = None):
        await self.require_private_chat()
        try:
            data = json.loads(self.message.text if content is None else content)
        except json.JSONDecodeError as error:
            return await self.answer([
                AnswerBody(
                    text=self.text.json_create_error(
                        f'Некорректный JSON: {error.msg} (позиция {error.pos})',
                    ),
                    reply_markup=self.IKB.back_to_menu(),
                )
            ])

        if isinstance(data, dict):
            data = [data]
        if not isinstance(data, list) or not data:
            return await self.answer([
                AnswerBody(
                    text=self.text.json_create_error(
                        'Ожидается JSON-объект или непустой массив объектов.',
                    ),
                    reply_markup=self.IKB.back_to_menu(),
                )
            ])

        questions = []
        for index, item in enumerate(data, start=1):
            if not isinstance(item, dict):
                return await self.answer([
                    AnswerBody(
                        text=self.text.json_create_error(
                            f'Элемент №{index} должен быть JSON-объектом.',
                        ),
                        reply_markup=self.IKB.back_to_menu(),
                    )
                ])
            try:
                question = QuestionCreate.model_validate(item)
            except ValidationError as error:
                detail = error.errors(include_url=False)[0]
                field = '.'.join(str(part) for part in detail['loc'])
                return await self.answer([
                    AnswerBody(
                        text=self.text.json_create_error(
                            f'Ошибка в вопросе №{index}, поле «{field}»: {detail["msg"]}.',
                        ),
                        reply_markup=self.IKB.back_to_menu(),
                    )
                ])

            question = question.model_copy(update={
                'body': question.body.strip(),
                'description': (
                    question.description.strip()
                    if question.description and question.description.strip()
                    else None
                ),
                'correct_answers': [
                    answer.strip()
                    for answer in question.correct_answers
                    if answer.strip()
                ],
                'incorrect_answers': [
                    answer.strip()
                    for answer in question.incorrect_answers
                    if answer.strip()
                ],
            })
            if not question.body:
                error = f'Вопрос №{index}: текст вопроса не может быть пустым.'
            elif not question.correct_answers:
                error = f'Вопрос №{index}: добавьте хотя бы один правильный ответ.'
            elif len(question.incorrect_answers) < 3:
                error = f'Вопрос №{index}: добавьте хотя бы три неправильных ответа.'
            else:
                error = None
            if error:
                return await self.answer([
                    AnswerBody(
                        text=self.text.json_create_error(error),
                        reply_markup=self.IKB.back_to_menu(),
                    )
                ])
            questions.append(question)

        similar_indexes = []
        for index, question in enumerate(questions, start=1):
            matches = (await self.logic.similar(question.body)).questions
            if matches:
                similar_indexes.append(f'№{index} ({self.text.similarity_methods(matches)})')
            if self.tg_id != self.settings.owner and any(match.similarity >= 0.9 for match in matches):
                return await self.answer([AnswerBody(
                    text=self.text.json_create_error(
                        f'Вопрос №{index}: найден существующий вопрос со сходством 90% или выше ({self.text.similarity_methods([match for match in matches if match.similarity >= 0.9])}). Измените вопрос и отправьте JSON снова.'
                    ),
                    reply_markup=self.IKB.back_to_menu(),
                )])

        author_id = self.user_id
        payloads = []
        for question in questions:
            request = QueryQuestionCreate(
                request_id=self.logic.request_id,
                purpose_user_id=author_id,
                question=question,
            )
            payloads.append({
                'request': request.model_dump(mode='json'),
                'author_tg_id': self.tg_id,
                'author_name': self.user.full_name,
                'status': 'pending',
                'is_anonim': False,
            })

        if await self.can_publish_without_moderation():
            published = 0
            for payload in payloads:
                if await self.store.question.auto_create_blocked(self.tg_id):
                    break
                try:
                    await self.publish_without_moderation(payload)
                except Exception as error:
                    self.botlog.logger.warning('Не удалось автоматически создать вопрос', error=str(error))
                    break
                published += 1
            await self.fsm.set_state()
            result = f'✅ Создано вопросов: {published} из {len(payloads)}.'
            if published < len(payloads):
                result += ' Неопубликованные вопросы можно отправить повторно отдельно.'
            return await self.answer([AnswerBody(text=result, reply_markup=self.IKB.menu())])

        if len(payloads) == 1:
            await self.send_to_moderation(payloads[0])
        else:
            [message] = await self.text_broadcast([Answer(
                chat_tg_id=self.settings.question_moderation_chat_id,
                text=self.text.moderation_batch_notification(payloads),
                message_thread_id=self.settings.question_create_topic_id,
                auto_delete=False,
            )], bot=self.bot)
            for index, payload in enumerate(payloads, 1):
                payload['moderation_message_id'] = -(message.message_id * 1000000 + index)
                payload['batch_message_id'] = message.message_id
                payload['batch_index'] = index
                payload['batch_count'] = len(payloads)
                await self.store.question.save_moderation(self.question_create_namespace, self.settings.question_moderation_chat_id, payload)
            await self.bot.edit_message_reply_markup(chat_id=self.settings.question_moderation_chat_id,
                message_id=message.message_id,
                reply_markup=await self.moderation_batch_keyboard(self.tg_id, message.message_id, len(payloads)))

        await self.fsm.set_state()
        return await self.answer([
            AnswerBody(
                text=(self.text.json_create_result(len(questions))
                      + ('\n\n⚠️ Найдены схожие вопросы для: ' + ', '.join(similar_indexes) + '.' if similar_indexes else '')),
                reply_markup=self.IKB.menu(),
            )
        ])

    async def create_input(self):
        value = self.message.text
        await self.require_private_chat()
        question_data = await self.fsm.get_value('create_question', {})
        step = await self.fsm.get_value('create_step', 'body')

        if step == 'confirm':
            return await self.review_create()
        elif step == 'body':
            if not value.strip():
                raise QuestionBodyError()
            question_data['body'] = value.strip()
            step = 'description'
        elif step == 'description':
            question_data['description'] = None if value.strip() == '-' else value.strip()
            step = 'tags'
        elif step == 'difficulty':
            step = 'tags'
        elif step == 'tags':
            question_data['tags'] = [] if value.strip() in ('', '-') else [tag.strip() for tag in value.splitlines() if tag.strip()]
            step = 'correct_answers'
        elif step in ('correct_answers', 'incorrect_answers'):
            answers = [line.strip() for line in value.splitlines() if line.strip()]
            minimum = 1 if step == 'correct_answers' else 3
            if len(answers) < minimum and step == 'correct_answers':
                raise AnswerCorrectError()
            elif len(answers) < minimum:
                raise AnswerInCorrectError()
            question_data[step] = answers
            if step == 'correct_answers':
                step = 'incorrect_answers'
            else:
                step = 'confirm'

        if await self.fsm.get_value('create_editing', False):
            step = 'confirm'
            await self.fsm.remove_value('create_editing')

        await self.fsm.update_data(create_question=question_data, create_step=step)
        if step == 'confirm':
            return await self.review_create()
        return await self.answer_question_step([
            AnswerBody(
                text=self.text.create_prompt(step),
                reply_markup=self.IKB.create_edit_prompt(
                    await self.fsm.get_value('create_editing', False),
                ),
            )
        ])

    async def edit_create_field(self, field: str):
        await self.require_private_chat()
        if field not in ('body', 'description', 'tags', 'correct_answers', 'incorrect_answers'):
            return await self.review_create()
        await self.fsm.update_data(create_step=field, create_editing=True)
        step_name = {
            'correct_answers': 'correct',
            'incorrect_answers': 'incorrect',
        }.get(field, field)
        question_data = await self.fsm.get_value('create_question', {})
        current_value = question_data.get(field)
        return await self.answer_question_step([
            AnswerBody(
                text=self.text.create_prompt(step_name, current_value),
                reply_markup=self.IKB.create_edit_prompt(show_review=True),
            )
        ])

    async def similar_create(self):
        await self.require_private_chat()
        question_data = await self.fsm.get_value('create_question', {})
        body = question_data.get('body', '').strip()
        if not body:
            return await self.review_create()
        await self.callback.answer()
        await self.bot.edit_message_text(
            chat_id=self.chat.id, message_id=self.message.message_id,
            text='⏳ Ищем схожие вопросы. Запрос отправлен, это может занять некоторое время.',
        )
        try:
            result = await self.logic.similar(body)
        except Exception:
            await self.bot.edit_message_text(
                chat_id=self.chat.id, message_id=self.message.message_id,
                text=self.text.create_confirmation(question_data),
                reply_markup=self.IKB.new.create_confirmation(),
            )
            raise
        blocked = self.tg_id != self.settings.owner and any(match.similarity >= 0.9 for match in result.questions)
        if result.questions:
            result_text = self.text.similar_create_warning(result.questions, blocked)
        else:
            result_text = '\n\n✅ Схожие вопросы не найдены.'
        return await self.bot.edit_message_text(
            chat_id=self.chat.id, message_id=self.message.message_id,
            text=self.text.create_confirmation(question_data) + result_text,
            reply_markup=self.IKB.new.create_confirmation(blocked=blocked),
        )

    async def review_create(self, matches=None):
        await self.require_private_chat()
        question_data = await self.fsm.get_value('create_question', {})
        steps = ('body', 'description', 'tags', 'correct_answers', 'incorrect_answers')
        missing_step = next(
            (
                step for step in steps
                if (
                    step == 'body' and not question_data.get(step)
                    or step == 'description' and step not in question_data
                    or step == 'tags' and step not in question_data
                    or step in ('correct_answers', 'incorrect_answers') and step not in question_data
                    or step == 'correct_answers' and not question_data.get(step)
                    or step == 'incorrect_answers' and len(question_data.get(step, [])) < 3
                )
            ),
            None,
        )
        if missing_step:
            await self.fsm.update_data(
                create_step=missing_step,
                create_editing=False,
            )
            step_name = {
                'correct_answers': 'correct',
                'incorrect_answers': 'incorrect',
            }.get(missing_step, missing_step)
            return await self.answer_question_step([
                AnswerBody(
                    text=self.text.create_prompt(
                        step_name,
                        question_data.get(missing_step),
                    ),
                    reply_markup=self.IKB.create_edit_prompt(
                        await self.fsm.get_value('create_editing', False),
                    ),
                )
            ])
        if matches is None:
            matches = (await self.logic.similar(question_data['body'])).questions
        blocked = self.tg_id != self.settings.owner and any(match.similarity >= 0.9 for match in matches)
        warning = self.text.similar_create_warning(matches, blocked)
        await self.fsm.update_data(create_step='confirm', create_editing=False)
        return await self.answer_question_step([
            AnswerBody(
                text=self.text.create_confirmation(question_data) + warning,
                reply_markup=self.IKB.create_confirmation(blocked=blocked),
            )
        ])

    async def submit_create(self, is_anonim: bool = False):
        await self.require_private_chat()
        question_data = await self.fsm.get_value('create_question', {})
        if not all(
            question_data.get(key)
            for key in ('body', 'correct_answers', 'incorrect_answers')
        ) or len(question_data.get('incorrect_answers', [])) < 3:
            return await self.review_create()
        matches = (await self.logic.similar(question_data['body'])).questions
        if self.tg_id != self.settings.owner and any(match.similarity >= 0.9 for match in matches):
            return await self.review_create(matches)
        author_id = self.user_id
        request = QueryQuestionCreate(
            request_id=self.logic.request_id,
            purpose_user_id=author_id,
            question=QuestionCreate(
                body=question_data['body'],
                description=question_data.get('description'),
                correct_answers=question_data['correct_answers'],
                incorrect_answers=question_data['incorrect_answers'],
                tags=question_data.get('tags') or None,
            ),
        )
        payload = {
            'request': request.model_dump(mode='json'),
            'author_tg_id': self.tg_id,
            'author_name': self.user.full_name,
            'status': 'pending',
            'is_anonim':is_anonim
        }
        if await self.can_publish_without_moderation():
            created = await self.publish_without_moderation(payload)
            result_text = self.text.moderation_author_approved(question_data['body'], created.activity_points)
        else:
            await self.send_to_moderation(payload)
            result_text = self.text.sent_to_moderation()
        await self.fsm.set_state()
        await self.fsm.remove_value('create_question')
        await self.fsm.remove_value('create_step')
        await self.fsm.remove_value('create_editing')
        return await self.answer([
            AnswerBody(
                text=result_text,
                reply_markup=self.IKB.menu(),
            )
        ])

    async def can_publish_without_moderation(self):
        topic = getattr(self.settings, 'question_auto_create_topic_id', None)
        if not topic or topic == self.settings.question_create_topic_id:
            return False
        if await self.store.question.auto_create_blocked(self.tg_id):
            return False
        return await self.logic.created_count() > 25

    async def publish_without_moderation(self, payload: dict):
        request = QueryQuestionCreate.model_validate(payload['request'])
        created = await self.logic.create(request)
        try:
            await self.text_broadcast([Answer(
                chat_tg_id=self.settings.question_moderation_chat_id,
                text=self.text.auto_created_notification(payload, created.question.question_id),
                reply_markup=self.ikb_class(self.tg_id).auto_create_block(int(payload['author_tg_id'])),
                message_thread_id=self.settings.question_auto_create_topic_id,
                auto_delete=False,
            )], bot=self.bot)
        except Exception as error:
            self.botlog.logger.warning('Не удалось отправить уведомление об автоматически созданном вопросе',
                                       question_id=created.question.question_id, error=str(error))
        return created

    async def send_to_moderation(self, payload: dict, *, result_id: int | None = None):
        operation = payload.get('operation', 'create')
        if operation == 'report' and result_id is None:
            raise QuestionModerationRequestError()
        if operation == 'update':
            message_thread_id = self.settings.question_update_topic_id
        elif operation == 'report':
            message_thread_id = self.settings.question_report_topic_id
        elif operation == 'create':
            message_thread_id = self.settings.question_create_topic_id
        else:
            message_thread_id = None
        [message] = await self.text_broadcast([Answer(
            chat_tg_id=self.settings.question_moderation_chat_id,
            text=self.text.moderation_notification(payload),
            reply_markup=self.ikb_class(self.tg_id).moderation_notification(moderation_author_id(payload)),
            message_thread_id=message_thread_id,
            auto_delete=False,
        )], bot=self.bot)
        payload['moderation_message_id'] = message.message_id
        namespace = self.moderation_namespaces[operation]
        try:
            if operation == 'report':
                await self.store.question.save_report_moderation(namespace, self.settings.question_moderation_chat_id, payload, result_id)
            else:
                await self.store.question.save_moderation(namespace, self.settings.question_moderation_chat_id, payload)
        except Exception:
            if operation == 'report':
                await self.bot.delete_message(self.settings.question_moderation_chat_id, message.message_id)
            raise
        return message

    @moderation_lock('callback')
    async def moderate(
        self,
        action: str,
        field: str = '',
        author_tg_id: int | None = None,
        list_context: tuple[str, int, int] | None = None,
        random_context: bool = False,
    ):
        await self.require_moderator()
        if author_tg_id is None:
            raise QuestionModerationRequestError()
        if action == 'batch':
            message_id, count, page = map(int, field.split(','))
            return await self.bot.edit_message_reply_markup(chat_id=self.chat.id, message_id=self.message.message_id,
                reply_markup=await self.moderation_batch_keyboard(author_tg_id, message_id, count, page))
        target = self.message.message_id
        head, sep, tail = field.partition(',')
        if head.lstrip('-').isdigit():
            target, field = int(head), tail
        report = await self.load_report(author_tg_id, target, pending_only=action in ('report_accept', 'report_reject', 'report_accept_no_comment'))
        if report is not None:
            return await self.moderate_report(report, action, list_context, random_context, field)
        payload, request, author_tg_id = await self.moderation_payload(author_tg_id, target)
        show_collapse = self.moderation_notification_view(payload, self.message.message_id)
        def targeted(markup):
            return self.IKB.moderation_target(markup, target)

        if action == 'collapse' and payload.get('batch_message_id'):
            batch_payloads = []
            for index in range(1, payload['batch_count'] + 1):
                raw = await self.store.question.get_moderation(
                    self.settings.question_moderation_chat_id, author_tg_id,
                    -(payload['batch_message_id'] * 1000000 + index), (self.question_create_namespace,),
                )
                if raw:
                    batch_payloads.append(json.loads(raw))
            return await self.bot.edit_message_text(chat_id=self.chat.id, message_id=self.message.message_id,
                text=self.text.moderation_batch_notification(batch_payloads),
                reply_markup=await self.moderation_batch_keyboard(author_tg_id, payload['batch_message_id'], payload['batch_count']))
        if action in ('open', 'collapse'):
            await self.clear_moderation_state()
            markup = targeted(self.IKB.new.moderation_request(author_tg_id, self.tg_id, payload.get('operation', 'create'), show_collapse=show_collapse)
                              if action == 'open' else self.IKB.new.moderation_notification(author_tg_id))
            if action == 'open' and list_context:
                operation, page, author = list_context
                if random_context:
                    markup.inline_keyboard.append([InlineKeyboardButton(
                        text='🎲 Другая случайная заявка',
                        callback_data=PendingRandomCall(tg_id=self.tg_id, operation=operation, author=author, page=page).pack(),
                    )])
                back = (PendingAuthorsCall(tg_id=self.tg_id, operation=operation, author=author, page=page, mode='questions')
                        if author else PendingQuestionsPageCall(tg_id=self.tg_id, operation=operation, page=page))
                markup.inline_keyboard.append([InlineKeyboardButton(text='↩️ К списку заявок', callback_data=back.pack())])
            return await self.bot.edit_message_text(
                chat_id=self.chat.id,
                message_id=self.message.message_id,
                text=self.text.moderation_payload(payload) if action == 'open' else self.text.moderation_notification(payload),
                reply_markup=markup,
            )
        if action == 'similar':
            await self.callback.answer()
            await self.bot.edit_message_text(
                chat_id=self.chat.id, message_id=self.message.message_id,
                text='⏳ Ищем схожие вопросы. Запрос отправлен, это может занять некоторое время.',
            )
            try:
                result = await self.logic.similar(request.question.body, limit=6)
            except Exception:
                await self.bot.edit_message_text(
                    chat_id=self.chat.id, message_id=self.message.message_id,
                    text=self.text.moderation_payload(payload),
                    reply_markup=targeted(self.IKB.new.moderation_request(author_tg_id, self.tg_id, payload.get('operation', 'create'), show_collapse=show_collapse)),
                )
                raise
            own_id = payload.get('question_id') if payload.get('operation') == 'update' else None
            questions = [question for question in result.questions if question.question_id != own_id][:5]
            if questions:
                lines = ['🔎 <b>Схожие вопросы</b>']
                for question in questions:
                    body = html.escape(question.body[:600])
                    method = self.text.similarity_methods([question])
                    lines.append(f'№{question.question_id} · {question.similarity:.0%} · {method}\n{body}')
                text = '\n\n'.join(lines)
            else:
                text = 'Схожие вопросы не найдены.'
            return await self.bot.edit_message_text(
                chat_id=self.chat.id,
                message_id=self.message.message_id,
                text=text,
                reply_markup=targeted(self.IKB.new.moderation_similar(author_tg_id)),
            )
        await self.clear_moderation_state()
        if action == 'edit':
            return await self.bot.edit_message_reply_markup(
                chat_id=self.chat.id,
                message_id=self.message.message_id,
                reply_markup=targeted(self.IKB.new.moderation_fields(author_tg_id)),
            )
        if action == 'back':
            return await self.bot.edit_message_reply_markup(
                chat_id=self.chat.id,
                message_id=self.message.message_id,
                reply_markup=targeted(self.IKB.new.moderation_request(
                    author_tg_id,
                    self.tg_id,
                    payload.get('operation', 'create'),
                    show_collapse=show_collapse,
                )),
            )
        if action == 'field':
            if field not in (
                'body',
                'description',
                'tags',
                'correct_answers',
                'incorrect_answers',
            ):
                raise QuestionModerationRequestError()
            await self.fsm.update_data(
                moderation_payload=payload,
                moderation_field=field,
                moderation_message_id=target,
                moderation_view_id=self.message.message_id,
                moderation_chat_id=self.chat.id,
            )
            await self.fsm.set_state(QuestionState.moderation_edit)
            current_value = getattr(request.question, field)
            [prompt] = await self.answer([AnswerBody(
                is_reply_answer=True,
                text=self.text.moderation_edit_prompt(field, current_value),
            )])
            await self.fsm.save_message(chat_id=self.chat.id, message_id=prompt.message_id)
            await self.fsm.update_data(moderation_prompt_id=prompt.message_id)
            return prompt
        if action == 'reject':
            await self.fsm.update_data(
                moderation_payload=payload,
                moderation_message_id=target,
                moderation_view_id=self.message.message_id,
                moderation_chat_id=self.chat.id,
            )
            await self.fsm.set_state(QuestionState.moderation_reason)
            [prompt] = await self.answer([AnswerBody(
                is_reply_answer=True,
                text=self.text.moderation_reason_prompt(),
            )])
            await self.fsm.save_message(chat_id=self.chat.id, message_id=prompt.message_id)
            await self.fsm.update_data(moderation_prompt_id=prompt.message_id)
            return prompt
        if action == 'approve':
            if payload.get('operation') == 'update':
                answer_ids = payload.get('answer_ids', {})
                q = request.question
                answers = []
                for field, is_correct in (('correct_answers', True), ('incorrect_answers', False)):
                    ids = answer_ids.get(field, [])
                    answers.extend(QuestionAnswerUpdate(answer_id=ids[index] if index < len(ids) else None, body=body, is_correct=is_correct) for index, body in enumerate(getattr(q, field)))
                update_values = {
                    'question_id': int(payload['question_id']),
                    'name': q.body,
                    'description': q.description,
                    'answers': answers,
                }
                if 'tags' in q.model_fields_set:
                    update_values['tags'] = q.tags
                update_request = QueryQuestionUpdate(question=QuestionUpdate(**update_values))
                created = await self.logic.update(update_request, user_id=request.purpose_user_id)
                author_message = self.text.moderation_author_updated(q.body)
            else:
                created = await self.logic.create(request)
                author_message = self.text.moderation_author_approved(payload['request']['question']['body'], created.activity_points)
            payload['status'] = 'approved'
            payload['question_id'] = getattr(created.question, 'question_id', payload.get('question_id'))
            await self.update_moderation_message(payload)
            try:
                await self.text_broadcast([Answer(
                    chat_tg_id=author_tg_id,
                    text=author_message,
                )], bot=self.bot)
            except TelegramForbiddenError:
                payload['author_notification_delivered'] = False
                await self.update_moderation_message(payload)
            return created
        raise QuestionModerationRequestError()

    async def load_report(self, author_tg_id: int, target: int, *, pending_only: bool = True):
        if author_tg_id == 0:
            raw = await self.store.question.get_anonymous_report(
                self.question_report_namespace, self.settings.question_moderation_chat_id, target,
            )
        else:
            raw = await self.store.question.get_moderation(
                self.settings.question_moderation_chat_id, author_tg_id, target, (self.question_report_namespace,),
            )
        if raw is None:
            return None
        payload = json.loads(raw)
        if (payload.get('operation') != 'report' or (pending_only and payload.get('status') != 'pending')
                or moderation_author_id(payload) != author_tg_id or int(payload['moderation_message_id']) != target):
            raise QuestionModerationRequestError()
        Question.model_validate(payload['question'])
        return payload

    async def report_submitter_user_id(self, payload: dict):
        return payload.get('author_user_id') or await self.logic.get_user_id(int(payload['author_tg_id']))

    async def report_moderation_markup(self, payload: dict, *, show_collapse: bool = False):
        user_id = await self.report_submitter_user_id(payload)
        mute = await self.store.question.get_report_mute(user_id)
        markup = self.IKB.new.report_moderation(
            moderation_author_id(payload), pending=payload.get('status') == 'pending',
            muted=mute is not None, show_collapse=show_collapse and payload.get('status') == 'pending',
            notification_failed=payload.get('status') == 'approved' and payload.get('question_author_notification_delivered') is False,
            question_deleted=payload.get('question_management') == 'delete',
        )
        return self.IKB.moderation_target(markup, int(payload['moderation_message_id']))

    async def moderate_report(self, payload: dict, action: str, list_context, random_context: bool, field: str = ''):
        target = int(payload['moderation_message_id'])
        author = moderation_author_id(payload)
        if action.startswith('question_') and payload.get('question_management') == 'delete':
            raise QuestionModerationRequestError()
        if action in ('question_hide', 'question_show', 'question_delete'):
            operation = action.removeprefix('question_')
            verb = {'hide': 'Скрыть', 'show': 'Показать', 'delete': 'Удалить'}[operation]
            return await self.bot.edit_message_text(chat_id=self.chat.id, message_id=self.message.message_id,
                text=self.text.report_payload(payload) + f'\n\n{verb} этот вопрос?',
                reply_markup=self.IKB.new.report_question_confirmation(author, target, operation))
        if action == 'question_confirm':
            if field not in ('hide', 'show', 'delete'):
                raise QuestionModerationRequestError()
            await self.logic.manage_question(payload['question_id'], field, moderator=True)
            payload['question_management'] = field
            await self.store.question.save_moderation(self.question_report_namespace, self.chat.id, payload)
            return await self.update_report_cards(payload, self.message.message_id)
        if action in ('open', 'collapse'):
            await self.clear_moderation_state()
            if action == 'open':
                markup = await self.report_moderation_markup(payload, show_collapse=self.message.message_id == target)
            else:
                if payload.get('status') != 'pending':
                    raise QuestionModerationRequestError()
                markup = self.IKB.moderation_target(self.IKB.new.moderation_notification(author), target)
            if action == 'open' and list_context:
                operation, page, filtered_author = list_context
                if random_context:
                    markup.inline_keyboard.append([InlineKeyboardButton(text='🎲 Другая случайная заявка', callback_data=PendingRandomCall(
                        tg_id=self.tg_id, operation=operation, author=filtered_author, page=page).pack())])
                back = (PendingAuthorsCall(tg_id=self.tg_id, operation=operation, author=filtered_author, page=page, mode='questions')
                        if filtered_author else PendingQuestionsPageCall(tg_id=self.tg_id, operation=operation, page=page))
                markup.inline_keyboard.append([InlineKeyboardButton(text='↩️ К списку заявок', callback_data=back.pack())])
            return await self.bot.edit_message_text(chat_id=self.chat.id, message_id=self.message.message_id,
                text=self.text.report_payload(payload) if action == 'open' else self.text.moderation_notification(payload), reply_markup=markup)
        if action == 'report_accept_no_comment':
            return await self.resolve_report(payload, True, '', self.message.message_id)
        if action == 'report_notify_author':
            if payload.get('status') != 'approved' or payload.get('question_author_notification_delivered') is not False:
                raise QuestionModerationRequestError()
            question_author = await self.logic.author(payload['question_id'])
            payload['question_author_user_id'] = question_author.author_user_id
            payload['question_author_notification_delivered'] = await self.notify_question_author(payload, question_author.author_tg_id)
            await self.store.question.save_moderation(self.question_report_namespace, self.chat.id, payload)
            return await self.update_report_cards(payload, self.message.message_id)
        if action not in ('report_accept', 'report_reject', 'report_mute', 'report_unmute'):
            raise QuestionModerationRequestError()
        await self.clear_moderation_state()
        await self.bot.edit_message_text(
            chat_id=self.chat.id, message_id=self.message.message_id,
            text=self.text.report_moderation_prompt(payload, action),
            reply_markup=self.IKB.new.report_moderation_prompt(author, target, accept=action == 'report_accept'),
        )
        await self.fsm.update_data(moderation_payload=payload, moderation_message_id=target,
            moderation_view_id=self.message.message_id, moderation_chat_id=self.chat.id,
            report_moderation_thread_id=self.message.message_thread_id, report_moderation_action=action)
        await self.fsm.save_message(self.chat.id, self.message.message_id)
        await self.fsm.set_state(QuestionState.report_moderation_reason)

    @moderation_lock('moderation_message_id')
    async def report_moderation_reason(self):
        await self.require_moderator()
        if (await self.fsm.get_value('moderation_chat_id') != self.chat.id
                or await self.fsm.get_value('report_moderation_thread_id') != self.message.message_thread_id):
            return
        payload = await self.fsm.get_value('moderation_payload')
        target = await self.fsm.get_value('moderation_message_id')
        view = await self.fsm.get_value('moderation_view_id')
        action = await self.fsm.get_value('report_moderation_action')
        if not payload or not target or action not in ('report_accept', 'report_reject', 'report_mute', 'report_unmute'):
            raise QuestionModerationRequestError()
        reason = (self.message.text or '').strip()
        restriction_action = action in ('report_mute', 'report_unmute')
        if action == 'report_mute':
            parts = reason.split(maxsplit=1)
            if len(parts) != 2 or not 1 <= len(parts[1]) <= 500:
                raise QuestionReportMuteInputError()
            duration_text, reason = parts
            duration = parse_positive_duration(duration_text.lower().translate(str.maketrans('гндчмс', 'ywdhms')))
        elif not 1 <= len(reason) <= 500:
            raise QuestionReportReasonError()
        else:
            duration = 0
        payload = await self.load_report(moderation_author_id(payload), target, pending_only=not restriction_action)
        if payload is None:
            raise QuestionModerationRequestError()
        if restriction_action:
            await self.change_report_mute(payload, action, duration, reason, view)
        else:
            await self.resolve_report(payload, action == 'report_accept', reason, view)
        try:
            await self.bot.delete_message(self.chat.id, self.message.message_id)
        except TelegramAPIError as error:
            self.botlog.logger.warning(error)

    async def change_report_mute(self, payload: dict, action: str, duration: int, reason: str, view: int):
        user_id = await self.report_submitter_user_id(payload)
        author_tg_id = int(payload['author_tg_id'])
        async with self.store.question.client.lock(f'question_report_mute_lock:{user_id}', timeout=60, blocking_timeout=5):
            previous = await self.store.question.get_report_mute(user_id)
            if self.tg_id != self.settings.owner and (duration > REPORT_MODERATOR_MUTE_LIMIT
                    or (previous and previous['duration'] > REPORT_MODERATOR_MUTE_LIMIT)):
                raise QuestionReportMuteDurationError()
            restriction = {'action': 'mute' if action == 'report_mute' else 'unmute',
                           'duration': duration, 'reason': reason, 'moderator_tg_id': self.tg_id}
            if action == 'report_mute':
                restriction['expires_at'] = datetime.now(timezone.utc).timestamp() + duration
            elif previous is None:
                raise QuestionModerationRequestError()
            payload['report_restriction'] = restriction
            await self.store.question.save_report_restriction(self.question_report_namespace, self.chat.id, payload, user_id, duration)
        await self.clear_moderation_state()
        await self.fsm.remove_message()
        await self.update_report_cards(payload, view)
        try:
            await self.text_broadcast([Answer(chat_tg_id=author_tg_id,
                text=self.text.report_restriction_notice(restriction))], bot=self.bot)
        except TelegramAPIError as error:
            self.botlog.logger.warning(error)

    async def resolve_report(self, payload: dict, accepted: bool, reason: str, view: int):
        if payload.get('status') != 'pending':
            raise QuestionModerationRequestError()
        payload.update(status='approved' if accepted else 'rejected', reason=reason, moderator_tg_id=self.tg_id)
        if accepted:
            payload['question_author_notification_delivered'] = False
        await self.store.question.save_moderation(self.question_report_namespace, self.chat.id, payload)
        await self.clear_moderation_state()
        await self.fsm.remove_message()
        if accepted:
            try:
                question_author = await self.logic.author(payload['question_id'])
            except (CoreError, CoreTimeoutError) as error:
                self.botlog.logger.warning(error)
            else:
                payload['question_author_user_id'] = question_author.author_user_id
                payload['question_author_notification_delivered'] = await self.notify_question_author(
                    payload, question_author.author_tg_id,
                )
        try:
            await self.text_broadcast([Answer(chat_tg_id=int(payload['author_tg_id']),
                text=self.text.report_resolution(payload['question_id'], accepted, reason))], bot=self.bot)
            payload['author_notification_delivered'] = True
        except TelegramAPIError as error:
            self.botlog.logger.warning(error)
            payload['author_notification_delivered'] = False
        await self.store.question.save_moderation(self.question_report_namespace, self.chat.id, payload)
        await self.update_report_cards(payload, view)

    async def notify_question_author(self, payload: dict, author_tg_id: int | None):
        if author_tg_id is None:
            return False
        try:
            await self.text_broadcast([Answer(
                chat_tg_id=author_tg_id, text=self.text.report_author_notification(payload),
                reply_markup=self.ikb_class(author_tg_id).question(Question.model_validate(payload['question'])),
            )], bot=self.bot)
        except TelegramAPIError as error:
            self.botlog.logger.warning(error)
            return False
        return True

    async def update_report_cards(self, payload: dict, view: int):
        target = int(payload['moderation_message_id'])
        for message_id in dict.fromkeys((target, view or target)):
            try:
                markup = await self.report_moderation_markup(payload, show_collapse=message_id == target)
                await self.bot.edit_message_text(chat_id=self.chat.id, message_id=message_id,
                    text=self.text.report_payload(payload), reply_markup=markup)
            except TelegramAPIError as error:
                if 'message to edit not found' not in str(error).lower() and 'message is not modified' not in str(error).lower():
                    self.botlog.logger.warning(error)

    @moderation_lock('moderation_message_id')
    async def moderation_edit_input(self):
        value = self.message.text
        await self.require_moderator()
        payload = await self.fsm.get_value('moderation_payload')
        field = await self.fsm.get_value('moderation_field')
        chat_id = await self.fsm.get_value('moderation_chat_id')
        message_id = await self.fsm.get_value('moderation_message_id')
        prompt_id = await self.fsm.get_value('moderation_prompt_id')
        if (
            not payload
            or not field
            or chat_id != self.chat.id
            or not message_id
            or not prompt_id
        ):
            raise QuestionModerationRequestError()

        payload = await self.load_pending(int(payload['author_tg_id']), int(message_id))
        request = QueryQuestionCreate.model_validate(payload['request'])
        if field == 'body':
            if not value.strip():
                raise QuestionBodyError()
            updated_value = value.strip()
        elif field == 'description':
            updated_value = None if value.strip() == '-' else value.strip()
        elif field == 'tags':
            updated_value = None if value.strip() in ('', '-') else [tag.strip() for tag in value.splitlines() if tag.strip()]
        elif field in ('correct_answers', 'incorrect_answers'):
            updated_value = [line.strip() for line in value.splitlines() if line.strip()]
            if field == 'correct_answers' and not updated_value:
                raise AnswerCorrectError()
            if field == 'incorrect_answers' and len(updated_value) < 3:
                raise AnswerInCorrectError()
        else:
            raise QuestionModerationRequestError()

        updated_question = request.question.model_copy(
            update={field: updated_value},
        )
        if field in ('correct_answers', 'incorrect_answers') and payload.get('operation') == 'update':
            payload.setdefault('answer_ids', {})[field] = payload.get('answer_ids', {}).get(field, [])[:len(updated_value)]
        updated_request = request.model_copy(update={'question': updated_question})
        payload['request'] = updated_request.model_dump(mode='json', exclude_unset=True)
        namespace = self.moderation_namespaces[payload.get('operation', 'create')]
        await self.store.question.save_moderation(namespace, self.settings.question_moderation_chat_id, payload, self.settings.data_ttl)
        view_id = await self.fsm.get_value('moderation_view_id') or message_id
        await self.bot.edit_message_text(
            text=self.text.moderation_payload(payload),
            chat_id=chat_id,
            message_id=view_id,
            reply_markup=self.IKB.moderation_target(self.IKB.new.moderation_request(
                int(payload['author_tg_id']),
                self.tg_id,
                payload.get('operation', 'create'),
                show_collapse=self.moderation_notification_view(payload, view_id),
            ), int(message_id)),
        )
        await self.clear_moderation_state()

    @moderation_lock('moderation_message_id')
    async def moderation_rejection_reason(self):
        reason = self.message.text
        await self.require_moderator()
        payload = await self.fsm.get_value('moderation_payload')
        message_id = await self.fsm.get_value('moderation_message_id')
        chat_id = await self.fsm.get_value('moderation_chat_id')
        prompt_id = await self.fsm.get_value('moderation_prompt_id')
        if (
            not payload
            or not message_id
            or chat_id != self.chat.id
            or not prompt_id
        ):
            raise QuestionModerationRequestError()
        if not reason.strip():
            raise QuestionModerationReasonError()

        payload = await self.load_pending(int(payload['author_tg_id']), int(message_id))
        payload['status'] = 'rejected'
        payload['reason'] = reason.strip()
        namespace = self.moderation_namespaces[payload.get('operation', 'create')]
        payload['moderation_message_id'] = int(message_id)
        await self.store.question.save_moderation(namespace, self.settings.question_moderation_chat_id, payload, self.settings.data_ttl)
        try:
            await self.text_broadcast([Answer(
                chat_tg_id=int(payload['author_tg_id']),
                text=self.text.moderation_author_rejected(payload['request']['question']['body'], reason.strip()),
            )], bot=self.bot)
        except TelegramForbiddenError:
            payload['author_notification_delivered'] = False
        await self.bot.edit_message_text(
            text=self.text.moderation_payload(payload),
            chat_id=chat_id,
            message_id=await self.fsm.get_value('moderation_view_id') or message_id,
            reply_markup=(await self.moderation_batch_keyboard(int(payload['author_tg_id']), payload['batch_message_id'], payload['batch_count']) if payload.get('batch_message_id') else None),
        )
        await self.clear_moderation_state()

    async def cancel_create(self):
        await self.clear_quiz()
        await self.fsm.set_state()
        await self.fsm.remove_value('create_question')
        await self.fsm.remove_value('create_step')
        await self.fsm.remove_value('create_editing')
        return await self.menu()
