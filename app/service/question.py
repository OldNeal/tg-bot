import json
import html
import random
import re
from io import BytesIO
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
from app.tg.callback.question import PendingAuthorsCall, PendingQuestionsPageCall, PendingRandomCall
from aiogram.types import InlineKeyboardButton
from app.tg.fsm.state import QuestionState
from app.tg.fsm.utils import QuestionFSM
from app.exception.question import (
    AnswerCorrectError,
    AnswerInCorrectError,
    QuestionBodyError,
    QuestionModerationPermissionError,
    QuestionModerationReasonError,
    QuestionModerationRequestError,
    QuestionPrivateChatError,
)
from app.validate.core import QueryQuestionCreate, QueryQuestionUpdate, QuestionCreate, QuestionUpdate, QuestionAnswerUpdate

ANSWER_QUESTION_TIME_LIMIT_MIN = 1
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
    def question_moderation_topic_id(self):
        return self.settings.question_create_topic_id

    async def pending_questions(self, operation: str = '', page: int = 0, author: int = 0):
        if operation == 'mine':
            await self.require_private_chat()
        else:
            await self.require_moderator()
        if not operation:
            topic_id = self.message.message_thread_id
            if topic_id and topic_id == self.settings.question_create_topic_id:
                operation = 'create'
            elif topic_id and topic_id == self.settings.question_update_topic_id:
                operation = 'update'
        if operation not in ('create', 'update', 'mine'):
            return await self.answer([
                AnswerBody(
                    text=self.text.pending_questions_menu(),
                    reply_markup=self.IKB.new.pending_questions_refresh(),
                )
            ])
        namespaces = {
            'create': (self.question_create_namespace,),
            'update': (self.question_update_namespace,),
            'mine': (self.question_create_namespace, self.question_update_namespace),
        }
        payloads = await self.store.question.pending_moderation(
            self.settings.question_moderation_chat_id,
            namespaces[operation],
            author_tg_id=self.tg_id if operation == 'mine' else (author or None),
        )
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

    async def load_pending(self, author_id: int, message_id: int):
        raw = await self.store.question.get_moderation(
            self.settings.question_moderation_chat_id, author_id, message_id,
            (self.question_create_namespace, self.question_update_namespace),
        )
        try:
            payload = json.loads(raw)
            if (int(payload['author_tg_id']) != author_id
                or int(payload['moderation_message_id']) != message_id
                or payload.get('status', 'pending') != 'pending'):
                raise ValueError()
            QueryQuestionCreate.model_validate(payload['request'])
        except (TypeError, ValueError, KeyError):
            raise QuestionModerationRequestError()
        return payload

    async def save_pending_change(self, payload: dict):
        namespace = self.question_update_namespace if payload.get('operation') == 'update' else self.question_create_namespace
        await self.store.question.save_moderation(namespace, self.settings.question_moderation_chat_id, payload, self.settings.data_ttl)
        if int(payload['moderation_message_id']) < 0:
            return
        try:
            await self.bot.edit_message_text(
                text=(self.text.moderation_notification(payload) if payload.get('status', 'pending') == 'pending' else self.text.moderation_payload(payload)),
                chat_id=self.settings.question_moderation_chat_id,
                message_id=int(payload['moderation_message_id']),
                reply_markup=(self.IKB.new.moderation_notification(int(payload['author_tg_id']))
                              if payload.get('status', 'pending') == 'pending' else None),
            )
        except TelegramBadRequest as error:
            if not any(value in error.message.lower() for value in ('message is not modified', 'message to edit not found')):
                raise

    @moderation_lock('author')
    async def pending_own_action(self, action: str, message_id: int, page: int = 0, field: str = ''):
        await self.require_private_chat()
        payload = await self.load_pending(self.tg_id, message_id)
        if action == 'withdraw':
            payload['status'] = 'withdrawn'
            await self.save_pending_change(payload)
            await self.fsm.set_state()
            return await self.pending_questions('mine', page)
        if action == 'field':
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
            text=text, reply_markup=self.IKB.new.pending_own(message_id, page, confirm=action == 'confirm'),
        )])

    @moderation_lock('pending_message_id')
    async def pending_own_input(self):
        await self.require_private_chat()
        message_id = await self.fsm.get_value('pending_message_id')
        page = await self.fsm.get_value('pending_page', 0)
        field = await self.fsm.get_value('pending_field')
        payload = await self.load_pending(self.tg_id, message_id)
        value = (self.message.text or '').strip()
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
        if operation not in ('', 'create', 'update'):
            raise QuestionModerationRequestError()
        namespaces = {
            '': (self.question_create_namespace, self.question_update_namespace),
            'create': (self.question_create_namespace,),
            'update': (self.question_update_namespace,),
        }
        payloads = await self.store.question.pending_moderation(
            self.settings.question_moderation_chat_id, namespaces[operation], author_tg_id=author or None,
        )
        if not payloads:
            return await self.answer([AnswerBody(
                text=self.text.pending_random_empty(),
                reply_markup=self.IKB.new.pending_random(operation, author, page),
            )])
        payload = random.choice(payloads)
        return await self.moderate(
            'open', str(payload['moderation_message_id']), int(payload['author_tg_id']),
            list_context=(operation, page, author), random_context=True,
        )

    async def pending_authors(self, operation: str, page: int = 0):
        await self.require_moderator()
        if operation not in ('create', 'update'):
            return await self.pending_questions()
        namespace = self.question_create_namespace if operation == 'create' else self.question_update_namespace
        payloads = await self.store.question.pending_moderation(
            self.settings.question_moderation_chat_id, (namespace,),
        )
        authors = {}
        for payload in payloads:
            try:
                author_id = int(payload['author_tg_id'])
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
        namespace = self.question_update_namespace if payload.get('operation') == 'update' else self.question_create_namespace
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
        try:
            return await self.text_broadcast([
                Answer(
                    text=self.text.quiz_timeout(answer),
                    reply_markup=self.IKB.new.quiz_result(),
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

    async def leave_quiz(self):
        question_id = await self.fsm.get_value('quiz_question_id')
        answer = await self.logic.answer_incorrect(question_id) if question_id else None
        await self.clear_quiz()
        return await self.answer([
            AnswerBody(
                text=self.text.leave_quiz(answer),
                reply_markup=self.IKB.quiz_result(),
            )
        ])

    async def menu(self):
        await self.clear_quiz()
        await self.fsm.set_state()
        return await self.answer([
            AnswerBody(
                text=self.text.menu(),
                reply_markup=self.IKB.menu(),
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
        return await self.answer([
            AnswerBody(
                text=self.text.quiz_result(answer),
                reply_markup=self.IKB.quiz_result(),
            )
        ])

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
        await self.fsm.update_data(edit_question=values, edit_step='confirm', edit_id=question_id)
        await self.fsm.set_state(QuestionState.edit)
        return await self.answer_question_step([AnswerBody(text=self.text.edit_confirmation(values), reply_markup=self.IKB.edit_confirmation(question_id))])

    async def edit_field(self, question_id: int, field: str):
        values = await self.fsm.get_value('edit_question', {})
        if field not in ('body', 'description', 'tags', 'correct_answers', 'incorrect_answers') or not values:
            return await self.start_edit(question_id)
        await self.fsm.update_data(edit_step=field)
        step = {'correct_answers': 'correct', 'incorrect_answers': 'incorrect'}.get(field, field)
        return await self.answer_question_step([AnswerBody(text=self.text.create_prompt(step, values.get(field)), reply_markup=self.IKB.edit_prompt(question_id, True))])

    async def edit_review(self, question_id: int):
        values = await self.fsm.get_value('edit_question', {})
        if not values:
            return await self.start_edit(question_id)
        await self.fsm.update_data(edit_step='confirm')
        return await self.answer_question_step([AnswerBody(text=self.text.edit_confirmation(values), reply_markup=self.IKB.edit_confirmation(question_id))])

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
        for key in ('edit_question', 'edit_step', 'edit_id', 'chat_id', 'message_id'):
            await self.fsm.remove_value(key)
        return await self.answer([AnswerBody(text=self.text.sent_to_moderation(), reply_markup=self.IKB.menu())])

    async def cancel_edit(self):
        for key in ('edit_question', 'edit_step', 'edit_id', 'chat_id', 'message_id'):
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

        if len(payloads) == 1:
            await self.send_to_moderation(payloads[0])
        else:
            [message] = await self.text_broadcast([Answer(
                chat_tg_id=self.settings.question_moderation_chat_id,
                text=f'📝 Новые вопросы: {len(payloads)}',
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
        await self.send_to_moderation({
            'request': request.model_dump(mode='json'),
            'author_tg_id': self.tg_id,
            'author_name': self.user.full_name,
            'status': 'pending',
            'is_anonim':is_anonim
        })
        await self.fsm.set_state()
        await self.fsm.remove_value('create_question')
        await self.fsm.remove_value('create_step')
        await self.fsm.remove_value('create_editing')
        return await self.answer([
            AnswerBody(
                text=self.text.sent_to_moderation(),
                reply_markup=self.IKB.menu(),
            )
        ])

    async def send_to_moderation(self, payload: dict):
        operation = payload.get('operation', 'create')
        if operation == 'update':
            message_thread_id = self.settings.question_update_topic_id
        elif operation == 'create':
            message_thread_id = self.settings.question_create_topic_id
        else:
            message_thread_id = None
        [message] = await self.text_broadcast([Answer(
            chat_tg_id=self.settings.question_moderation_chat_id,
            text=self.text.moderation_notification(payload),
            reply_markup=self.ikb_class(self.tg_id).moderation_notification(int(payload['author_tg_id'])),
            message_thread_id=message_thread_id,
            auto_delete=False,
        )], bot=self.bot)
        payload['moderation_message_id'] = message.message_id
        namespace = self.question_update_namespace if operation == 'update' else self.question_create_namespace
        await self.store.question.save_moderation(
            namespace,
            self.settings.question_moderation_chat_id,
            payload
        )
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
        payload, request, author_tg_id = await self.moderation_payload(author_tg_id, target)
        show_collapse = self.moderation_notification_view(payload, self.message.message_id)
        def targeted(markup):
            return self.IKB.moderation_target(markup, target)

        if action == 'collapse' and payload.get('batch_message_id'):
            return await self.bot.edit_message_text(chat_id=self.chat.id, message_id=self.message.message_id,
                text=f"📝 Новые вопросы: {payload['batch_count']}",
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
        namespace = self.question_update_namespace if payload.get('operation') == 'update' else self.question_create_namespace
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
        namespace = self.question_update_namespace if payload.get('operation') == 'update' else self.question_create_namespace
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
