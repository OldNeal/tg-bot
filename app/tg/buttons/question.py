from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import settings
from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.deep.base import QuestionDeep
from app.tg.callback.question import (
    ReceivedReportsCall,
    QuestionCreateCall,
    QuestionModerationCall,
    QuestionAutoCreateBlockCall,
    PendingQuestionsPageCall,
    PendingAuthorsCall,
    PendingRandomCall,
    PendingModerationOpenCall,
    PendingOwnCall,
    PendingQuestionsRefreshCall,
    QuestionMenuCall,
    QuestionMineCall,
    QuestionRandomCall,
    QuestionStartCreateCall,
    QuestionStartJsonCreateCall,
    QuestionUserStatsCall,
    QuestionLimitsCall,
    QuestionLeaveQuizCall,
    QuestionLeaveQuizConfirmCall,
    QuestionPageCall,
    QuestionQuizAnswerCall,
    QuestionSelectCall,
    QuestionEditCall,
    QuestionDeleteCall,
    QuestionEditDraftCall,
    QuestionReportCall,
    moderation_author_id,
)
from app.validate.core import Question, QuestionAnswer


class QuestionIKB(BotIKB):
    def auto_create_block(self, author_tg_id: int, blocked: bool = False):
        self.builder.button(
            text='✅ Разблокировать автосоздание' if blocked else '🚫 Заблокировать автосоздание',
            callback_data=QuestionAutoCreateBlockCall(tg_id=author_tg_id, blocked=not blocked),
        )
        return self.builder.as_markup()

    def pending_questions_refresh(self, operation: str = '', page: int = 0, page_count: int = 1, author: int = 0, payloads: list[dict] | None = None):
        if operation in ('mine', 'mine_reports', 'create', 'update', 'report'):
            for payload in payloads or []:
                question = payload['question'] if payload.get('operation') == 'report' else payload['request']['question']
                body = ' '.join(question['body'].split()) or 'Вопрос без текста'
                label = body[:40] + ('…' if len(body) > 40 else '')
                if payload.get('operation') == 'report':
                    label = '🚩 ' + label
                message_id = int(payload['moderation_message_id'])
                if operation in ('mine', 'mine_reports'):
                    self.builder.button(text=label, callback_data=PendingOwnCall(
                        tg_id=self.tg_id, action='open', message_id=message_id, page=page))
                else:
                    self.builder.button(text=label, callback_data=PendingModerationOpenCall(
                        tg_id=moderation_author_id(payload), message_id=message_id,
                        operation=operation, page=page, filtered=bool(author)))
        if operation not in ('mine', 'mine_reports'):
            for value, label in (('create', '➕ Новые вопросы'), ('update', '✏️ Изменения вопросов'), ('report', '🚩 Жалобы на вопросы')):
                self.builder.button(
                    text=label,
                    callback_data=PendingQuestionsRefreshCall(tg_id=self.tg_id, operation=value),
                )
        if operation not in ('mine', 'mine_reports'):
            self.builder.button(text='🎲 Случайная заявка', callback_data=PendingRandomCall(
                tg_id=self.tg_id, operation=operation, author=author, page=page))
        if operation in ('create', 'update', 'report'):
            self.builder.button(text='👤 Авторы', callback_data=PendingAuthorsCall(tg_id=self.tg_id, operation=operation))
            if author:
                self.builder.button(text='✖️ Сбросить автора', callback_data=PendingAuthorsCall(tg_id=self.tg_id, operation=operation, mode='questions'))
        if operation:
            self.builder.button(
                text='🔄 Обновить список',
                callback_data=(PendingAuthorsCall(tg_id=self.tg_id, operation=operation, author=author, page=page, mode='questions') if author else PendingQuestionsPageCall(tg_id=self.tg_id, operation=operation, page=page, refresh=True)),
            )
        sizes = [1] * len(payloads or []) if operation in ('mine', 'mine_reports', 'create', 'update', 'report') else []
        if operation not in ('mine', 'mine_reports'):
            sizes.extend([2, 1, 2 if operation in ('create', 'update', 'report') else 1])
        if author and operation in ('create', 'update', 'report'):
            sizes.append(1)
        if operation:
            sizes.append(1)
        self.builder.adjust(*(sizes or [1]))
        navigation = []
        for label, offset in (('⏪', -5), ('⬅️', -1), ('➡️', 1), ('⏩', 5)):
            target = page + offset
            if 0 <= target < page_count:
                navigation.append(InlineKeyboardButton(
                    text=label,
                    callback_data=(PendingAuthorsCall(tg_id=self.tg_id, operation=operation, author=author, page=target, mode='questions') if author else PendingQuestionsPageCall(tg_id=self.tg_id, operation=operation, page=target)).pack(),
                ))
        if navigation:
            self.builder.row(*navigation)
        if operation in ('mine', 'mine_reports'):
            self.builder.row(InlineKeyboardButton(
                text='↩️ К меню жалоб' if operation == 'mine_reports' else '↩️ К моим вопросам',
                callback_data=QuestionMenuCall(action='reports' if operation == 'mine_reports' else 'questions', tg_id=self.tg_id).pack(),
            ))
        return self.builder.as_markup()

    def pending_own(self, message_id: int, page: int, *, confirm: bool = False, prompt: bool = False, report: bool = False):
        if not confirm and not prompt and not report:
            for field, label in (('body', '❔ Текст вопроса'), ('description', '📜 Описание'),
                                 ('tags', '🏷 Теги'), ('correct_answers', '✅ Правильные ответы'),
                                 ('incorrect_answers', '❌ Неправильные ответы')):
                self.builder.button(text=label, callback_data=PendingOwnCall(
                    tg_id=self.tg_id, action='field', message_id=message_id, page=page, field=field))
        if not confirm and not prompt:
            if not report:
                self.builder.button(text='🔄 Отправить заново', callback_data=PendingOwnCall(
                    tg_id=self.tg_id, action='resend', message_id=message_id, page=page))
            if report:
                self.builder.button(text='✏️ Изменить причину', callback_data=PendingOwnCall(
                    tg_id=self.tg_id, action='field', message_id=message_id, page=page, field='report_reason'))
            self.builder.button(text='🗑 Отозвать заявку', callback_data=PendingOwnCall(
                tg_id=self.tg_id, action='confirm', message_id=message_id, page=page))
        if confirm:
            self.builder.button(text='🗑 Подтвердить отзыв', callback_data=PendingOwnCall(
                tg_id=self.tg_id, action='withdraw', message_id=message_id, page=page))
        if confirm or prompt:
            self.builder.button(text='↩️ К заявке', callback_data=PendingOwnCall(
                tg_id=self.tg_id, action='open', message_id=message_id, page=page))
        else:
            self.builder.button(text='↩️ К моим заявкам', callback_data=PendingQuestionsPageCall(
                tg_id=self.tg_id, operation='mine_reports' if report else 'mine', page=page))
        return self.builder.adjust(1).as_markup()

    def pending_random(self, operation: str, author: int, page: int, payload: dict | None = None):
        if payload:
            self.builder.button(text='📋 Открыть карточку', callback_data=QuestionModerationCall(
                action='open', tg_id=moderation_author_id(payload), field=str(payload['moderation_message_id'])))
        self.builder.button(text='🎲 Другая случайная заявка', callback_data=PendingRandomCall(
            tg_id=self.tg_id, operation=operation, author=author, page=page))
        self.builder.button(text='↩️ К каталогу', callback_data=PendingAuthorsCall(
            tg_id=self.tg_id, operation=operation, author=author, page=page, mode='questions'))
        return self.builder.adjust(1).as_markup()

    def pending_authors(self, operation: str, authors: list[tuple[int, str, int]], page: int, page_count: int):
        for author_id, name, count in authors:
            self.builder.button(text=f'{name[:35]} ({count})', callback_data=PendingAuthorsCall(
                tg_id=self.tg_id, operation=operation, author=author_id, mode='questions'))
        self.builder.adjust(1)
        navigation = []
        for label, target in (('⬅️', page - 1), ('➡️', page + 1)):
            if 0 <= target < page_count:
                navigation.append(InlineKeyboardButton(text=label, callback_data=PendingAuthorsCall(
                    tg_id=self.tg_id, operation=operation, page=target).pack()))
        if navigation:
            self.builder.row(*navigation)
        self.builder.row(InlineKeyboardButton(text='↩️ Ко всем вопросам', callback_data=PendingQuestionsRefreshCall(
            tg_id=self.tg_id, operation=operation).pack()))
        return self.builder.as_markup()

    def menu(self):
        self.builder.button(text='🎲 Ответить на случайный вопрос', callback_data=QuestionRandomCall(tg_id=self.tg_id))
        self.builder.button(text='📊 Моя статистика', callback_data=QuestionUserStatsCall(tg_id=self.tg_id))
        self.builder.button(text='⚡ Лимиты ответов', callback_data=QuestionLimitsCall(tg_id=self.tg_id))
        self.builder.button(text='📝 Мои вопросы', callback_data=QuestionMenuCall(action='questions', tg_id=self.tg_id))
        self.builder.button(text='🚩 Жалобы', callback_data=QuestionMenuCall(action='reports', tg_id=self.tg_id))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(1, 2, 2, 1).as_markup()

    def questions_menu(self):
        self.builder.button(text='📝 Мои вопросы', callback_data=QuestionMineCall(tg_id=self.tg_id))
        self.builder.button(text='⏳ На модерации', callback_data=PendingQuestionsRefreshCall(
            tg_id=self.tg_id, operation='mine'))
        self.builder.button(text='➕ Создать вопрос', callback_data=QuestionStartCreateCall(tg_id=self.tg_id))
        self.builder.button(text='📋 Создать через JSON', callback_data=QuestionStartJsonCreateCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ К меню вопросов', callback_data=QuestionMenuCall(action='menu', tg_id=self.tg_id))
        return self.builder.adjust(2, 2, 1).as_markup()

    def reports_menu(self):
        self.builder.button(text='🚩 Мои жалобы', callback_data=PendingQuestionsRefreshCall(
            tg_id=self.tg_id, operation='mine_reports'))
        self.builder.button(text='📩 Жалобы на мои вопросы', callback_data=ReceivedReportsCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ К меню вопросов', callback_data=QuestionMenuCall(action='menu', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def received_reports(self, payloads: list[dict], page: int, page_count: int, *, detail: bool = False):
        if not detail:
            for payload in payloads:
                body = ' '.join(payload['question']['body'].split()) or 'Вопрос без текста'
                label = body[:40] + ('…' if len(body) > 40 else '')
                self.builder.button(text='🚩 ' + label, callback_data=ReceivedReportsCall(
                    tg_id=self.tg_id, page=page, message_id=int(payload['moderation_message_id'])))
            self.builder.adjust(1)
            navigation = []
            for label, target in (('⬅️', page - 1), ('➡️', page + 1)):
                if 0 <= target < page_count:
                    navigation.append(InlineKeyboardButton(text=label, callback_data=ReceivedReportsCall(
                        tg_id=self.tg_id, page=target).pack()))
            if navigation:
                self.builder.row(*navigation)
        self.builder.row(InlineKeyboardButton(
            text='↩️ К списку жалоб' if detail else '↩️ К меню жалоб',
            callback_data=(ReceivedReportsCall(tg_id=self.tg_id, page=page) if detail
                           else QuestionMenuCall(action='reports', tg_id=self.tg_id)).pack()))
        return self.builder.as_markup()

    def back_to_menu(self):
        self.builder.button(
            text='↩️ К меню вопросов',
            callback_data=QuestionMenuCall(action='menu', tg_id=self.tg_id),
        )
        return self.builder.as_markup()

    def question_list(
        self,
        questions: list[Question],
        page: int,
        max_page: int,
    ):
        for index, question in enumerate(questions):
            label = question.body[:40]
            if len(question.body) > 40:
                label += '…'
            if question.is_hidden is True:
                label = '🙈 ' + label
            self.builder.button(
                text=label,
                callback_data=QuestionSelectCall(
                    page=page,
                    index=index,
                    tg_id=self.tg_id,
                ),
            )
        self.builder.adjust(1)

        pages = []
        for offset, label in ((-5, '⏪'), (-1, '⬅️'), (1, '➡️'), (5, '⏩')):
            target = page + offset
            if 0 <= target < max_page:
                pages.append(InlineKeyboardButton(
                    text=label,
                    callback_data=QuestionPageCall(page=target, tg_id=self.tg_id).pack(),
                ))
        if pages:
            self.builder.row(*pages)

        self.builder.row(InlineKeyboardButton(
            text='↩️ К моим вопросам',
            callback_data=QuestionMenuCall(action='questions', tg_id=self.tg_id).pack(),
        ))
        return self.builder.as_markup()

    def question(self, question: Question, page: int = 0):
        self.builder.button(
            text='✏️ Изменить вопрос',
            callback_data=QuestionEditCall(action='open', question_id=question.question_id, tg_id=self.tg_id),
        )
        actions = []
        if question.is_hidden is not True:
            actions.append(('hide', '🙈 Скрыть вопрос'))
        if question.is_hidden is not False:
            actions.append(('show', '👁 Показать вопрос'))
        actions.append(('delete', '🗑 Удалить вопрос'))
        for action, label in actions:
            self.builder.button(text=label, callback_data=QuestionDeleteCall(
                question_id=question.question_id, page=page, action=action, tg_id=self.tg_id))
        self.builder.button(
            text='↩️ К моим вопросам',
            callback_data=QuestionMineCall(page=page, tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()

    def question_manage_confirmation(self, question_id: int, page: int, action: str):
        self.builder.button(text='✅ Подтвердить', callback_data=QuestionDeleteCall(
            question_id=question_id, page=page, action=action, confirm=True, tg_id=self.tg_id))
        self.builder.button(text='↩️ К моим вопросам', callback_data=QuestionMineCall(page=page, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def quiz(self, question_id: int, answers: list[QuestionAnswer]):
        for index, answer in enumerate(answers, start=1):
            self.builder.button(
                text=str(index),
                callback_data=QuestionQuizAnswerCall(
                    question_id=question_id,
                    answer_id=answer.answer_id,
                    tg_id=self.tg_id,
                ),
            )
        self.builder.adjust(5, repeat=True)
        self.builder.row(
            InlineKeyboardButton(
                text='↩️ Отказаться отвечать',
                callback_data=QuestionLeaveQuizCall(tg_id=self.tg_id).pack(),
            ),
        )
        return self.builder.as_markup()

    def quiz_leave_confirmation(self, markup: InlineKeyboardMarkup, *, confirming: bool):
        rows = markup.inline_keyboard[:-1]
        if confirming:
            buttons = [
                InlineKeyboardButton(
                    text='❌ Да, засчитать ошибку',
                    callback_data=QuestionLeaveQuizConfirmCall(tg_id=self.tg_id, confirm=True).pack(),
                ),
                InlineKeyboardButton(
                    text='↩️ Продолжить',
                    callback_data=QuestionLeaveQuizConfirmCall(tg_id=self.tg_id, confirm=False).pack(),
                ),
            ]
        else:
            buttons = [InlineKeyboardButton(
                text='↩️ Отказаться отвечать',
                callback_data=QuestionLeaveQuizCall(tg_id=self.tg_id).pack(),
            )]
        return InlineKeyboardMarkup(inline_keyboard=[*rows, buttons])

    def quiz_result(self, result_id: int | None = None):
        self.builder.button(
            text='🎲 Другой вопрос',
            callback_data=QuestionRandomCall(tg_id=self.tg_id),
        )
        if result_id is not None:
            self.builder.button(text='🚩 Пожаловаться на вопрос', callback_data=QuestionReportCall(
                tg_id=self.tg_id, action='open', result_id=result_id))
        self.builder.button(
            text='↩️ К меню вопросов',
            callback_data=QuestionMenuCall(action='menu', tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()

    def report_prompt(self, result_id: int, *, review: bool = False):
        if review:
            self.builder.button(text='👻 Отправить анонимно', callback_data=QuestionReportCall(
                tg_id=self.tg_id, action='submit_anon', result_id=result_id))
            self.builder.button(text='📨 Отправить жалобу', callback_data=QuestionReportCall(
                tg_id=self.tg_id, action='submit', result_id=result_id))
            self.builder.button(text='✏️ Изменить причину', callback_data=QuestionReportCall(
                tg_id=self.tg_id, action='edit', result_id=result_id))
        self.builder.button(text='↩️ Отмена', callback_data=QuestionReportCall(
            tg_id=self.tg_id, action='cancel', result_id=result_id))
        return self.builder.adjust(1).as_markup()

    def report_moderation(self, author_tg_id: int, *, show_collapse: bool = False, pending: bool = True, muted: bool = False, notification_failed: bool = False, question_deleted: bool = False):
        actions = [('report_accept', '✅ Принять жалобу'), ('report_reject', '❌ Отклонить жалобу')] if pending else []
        if not question_deleted:
            actions.extend([('question_hide', '🙈 Скрыть вопрос'), ('question_show', '👁 Показать вопрос'), ('question_delete', '🗑 Удалить вопрос')])
        actions.append(('report_mute', '🔇 Ограничить отправку жалоб'))
        if muted:
            actions.append(('report_unmute', '🔊 Снять ограничение'))
        if notification_failed:
            actions.append(('report_notify_author', '🔄 Повторить отправку автору'))
        for action, label in actions:
            self.builder.button(text=label, callback_data=QuestionModerationCall(
                tg_id=author_tg_id, action=action))
        if show_collapse:
            self.builder.button(text='↩️ Свернуть карточку', callback_data=QuestionModerationCall(
                tg_id=author_tg_id, action='collapse'))
        return self.builder.adjust(1).as_markup()

    def report_question_confirmation(self, author_tg_id: int, target: int, action: str):
        self.builder.button(text='✅ Подтвердить', callback_data=QuestionModerationCall(
            tg_id=author_tg_id, action='question_confirm', field=f'{target},{action}'))
        self.builder.button(text='↩️ К жалобе', callback_data=QuestionModerationCall(
            tg_id=author_tg_id, action='open', field=str(target)))
        return self.builder.adjust(1).as_markup()

    def report_moderation_prompt(self, author_tg_id: int, target: int, *, accept: bool = False):
        if accept:
            self.builder.button(text='✅ Принять без комментария', callback_data=QuestionModerationCall(
                tg_id=author_tg_id, action='report_accept_no_comment', field=str(target)))
        self.builder.button(text='↩️ К жалобе', callback_data=QuestionModerationCall(
            tg_id=author_tg_id, action='open', field=str(target)))
        return self.builder.as_markup()

    def create_confirmation(self, blocked: bool = False):
        self.builder.button(text='🔎 Найти схожие вопросы', callback_data=QuestionCreateCall(action='similar', tg_id=self.tg_id))
        labels = {
            'body': '❔ Изменить вопрос',
            'description': '📜 Изменить описание',
            'tags': '🏷 Изменить теги',
            'correct_answers': '✏️ Изменить правильные ответы',
            'incorrect_answers': '✏️ Изменить неправильные ответы',
        }
        for field, text in labels.items():
            self.builder.button(
                text=text,
                callback_data=QuestionCreateCall(
                    action='edit',
                    field=field,
                    tg_id=self.tg_id,
                ),
            )
        if not blocked:
            self.builder.button(
                text='👻 Создать анонимно',
                callback_data=QuestionCreateCall(action='submit', tg_id=self.tg_id, is_anonim=True),
            )
            self.builder.button(
                text='✅ Создать вопрос',
                callback_data=QuestionCreateCall(action='submit', tg_id=self.tg_id),
            )
        self.builder.button(
            text='❌ Отменить',
            callback_data=QuestionCreateCall(action='cancel', tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()

    def edit_confirmation(self, edit_ref: str):
        labels = {
            'body': '❔ Изменить вопрос', 'description': '📜 Изменить описание',
            'tags': '🏷 Изменить теги',
            'correct_answers': '✏️ Изменить правильные ответы',
            'incorrect_answers': '✏️ Изменить неправильные ответы',
        }
        for field, label in labels.items():
            self.builder.button(text=label, callback_data=QuestionEditDraftCall(edit_ref=edit_ref, action='field', field=field, tg_id=self.tg_id))
        self.builder.button(text='✅ Отправить на модерацию', callback_data=QuestionEditDraftCall(edit_ref=edit_ref, action='submit', tg_id=self.tg_id))
        self.builder.button(text='❌ Отменить', callback_data=QuestionEditDraftCall(edit_ref=edit_ref, action='cancel', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def edit_prompt(self, edit_ref: str, show_review: bool = False):
        if show_review:
            self.builder.button(text='↩️ К проверке', callback_data=QuestionEditDraftCall(edit_ref=edit_ref, action='review', tg_id=self.tg_id))
        self.builder.button(text='❌ Отменить редактирование', callback_data=QuestionEditDraftCall(edit_ref=edit_ref, action='cancel', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def create_edit_prompt(self, show_review: bool = False):
        self.builder.button(
            text='⚖️ Правила создания',
            url=settings.docs_url + 'question/base/#rules',
        )
        if show_review:
            self.builder.button(
                text='↩️ К проверке',
                callback_data=QuestionCreateCall(action='review', tg_id=self.tg_id),
            )
        self.builder.button(
            text='❌ Отменить создание',
            callback_data=QuestionCreateCall(action='cancel', tg_id=self.tg_id),
        )
        return self.builder.adjust(1).as_markup()

    def moderation_batch(self, author: int, message_id: int, count: int, page: int = 0, pending: set[int] | None = None):
        start = page * 20
        for index in range(start + 1, min(start + 20, count) + 1):
            if pending is not None and index not in pending:
                continue
            self.builder.button(text=str(index), callback_data=QuestionModerationCall(
                action='open', tg_id=author, field=str(-(message_id * 1000000 + index))))
        self.builder.adjust(5)
        for label, target in (('⬅️', page - 1), ('➡️', page + 1)):
            if 0 <= target and target * 20 < count:
                self.builder.row(InlineKeyboardButton(text=label, callback_data=QuestionModerationCall(
                    action='batch', tg_id=author, field=f'{message_id},{count},{target}').pack()))
        return self.builder.as_markup()

    @staticmethod
    def moderation_target(markup, target: int):
        for row in markup.inline_keyboard:
            for button in row:
                call = QuestionModerationCall.unpack(button.callback_data)
                call.field = f'{target},{call.field}'
                button.callback_data = call.pack()
        return markup

    def moderation_notification(self, author_tg_id: int):
        self.builder.button(text='📋 Открыть карточку', callback_data=QuestionModerationCall(action='open', tg_id=author_tg_id))
        return self.builder.as_markup()

    def moderation_similar(self, author_tg_id: int):
        self.builder.button(text='↩️ К заявке', callback_data=QuestionModerationCall(action='open', tg_id=author_tg_id))
        return self.builder.as_markup()

    def moderation_request(self, author_tg_id: int, moderator_tg_id: int | None = None, operation: str = 'create', *, show_collapse: bool = False):
        self.builder.button(text='🔎 Найти схожие вопросы', callback_data=QuestionModerationCall(action='similar', tg_id=author_tg_id))
        self.builder.button(
                text='✅ Опубликовать' if operation == 'update' else '✅ Создать',
                callback_data=QuestionModerationCall(
                    action='approve',
                    tg_id=author_tg_id,
                ),
            )
        self.builder.button(
            text='✏️ Изменить',
            callback_data=QuestionModerationCall(
                action='edit',
                tg_id=author_tg_id,
            ),
        )
        self.builder.button(
            text='❌ Отклонить',
            callback_data=QuestionModerationCall(
                action='reject',
                tg_id=author_tg_id,
            ),
        )
        if show_collapse:
            self.builder.button(text='↩️ Свернуть карточку', callback_data=QuestionModerationCall(action='collapse', tg_id=author_tg_id))
        return self.builder.adjust(1).as_markup()

    def moderation_fields(self, author_tg_id: int):
        labels = {
            'body': '❔ Текст вопроса',
            'description': '📜 Описание',
            'tags': '🏷 Теги',
            'correct_answers': '✅ Правильные ответы',
            'incorrect_answers': '❌ Неправильные ответы',
        }
        for field, label in labels.items():
            self.builder.button(
                text=label,
                callback_data=QuestionModerationCall(
                    action='field',
                    field=field,
                    tg_id=author_tg_id,
                ),
            )
        self.builder.button(
            text='↩️ К заявке',
            callback_data=QuestionModerationCall(
                action='back',
                tg_id=author_tg_id,
            ),
        )
        return self.builder.adjust(1).as_markup()

    def deep_menu(self, message_id: int | None = None, chat_id: int | None = None):
        return self.builder.button(text='🗨️ Перейти в лс', url=QuestionDeep(message_id=message_id, chat_id=chat_id).url()).as_markup()
