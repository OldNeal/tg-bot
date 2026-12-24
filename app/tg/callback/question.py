from app.tg.callback.base import BaseCall, PageCall


class QuestionMenuCall(BaseCall, prefix='qm', full_name='question_menu'):
    action: str = 'menu'
    page: int = 0


class QuestionMineCall(BaseCall, prefix='qm2', full_name='question_mine'):
    page: int = 0


class QuestionRandomCall(BaseCall, prefix='qr', full_name='question_random'):
    pass


class QuestionRandomDifficultyCall(BaseCall, prefix='qrd', full_name='question_random_difficulty'):
    difficulty: int


class QuestionRandomFilterCall(BaseCall, prefix='qrf', full_name='question_random_filter'):
    action: str


class QuestionStartCreateCall(BaseCall, prefix='qsc', full_name='question_start_create'):
    pass


class QuestionStartJsonCreateCall(BaseCall, prefix='qsj', full_name='question_start_json'):
    pass

class QuestionEditCall(BaseCall, prefix='qe', full_name='question_edit'):
    action: str = 'open'
    question_id: int = 0
    field: str = ''


class QuestionDeleteCall(BaseCall, prefix='qdel', full_name='question_delete'):
    question_id: int
    page: int = 0
    action: str = 'delete'
    confirm: bool = False


class QuestionUserStatsCall(BaseCall, prefix='qu', full_name='question_userstats'):
    pass


class QuestionLimitsCall(BaseCall, prefix='ql', full_name='question_limits'):
    pass


class QuestionLeaveQuizCall(BaseCall, prefix='qlq', full_name='question_leave_quiz'):
    pass


class QuestionLeaveQuizConfirmCall(BaseCall, prefix='qlqc', full_name='question_leave_quiz_confirm'):
    confirm: bool


class QuestionCreateCall(BaseCall, prefix='qc', full_name='question_create'):
    action: str
    field: str = ''
    is_anonim: bool = False


class QuestionSelectCall(BaseCall, prefix='qs', full_name='question_select'):
    page: int
    index: int


class QuestionQuizAnswerCall(BaseCall, prefix='qqa', full_name='question_quiz_answer'):
    question_id: int
    answer_id: int


class QuestionReportCall(BaseCall, prefix='qrep', full_name='question_report'):
    action: str
    result_id: int


def moderation_author_id(payload: dict) -> int:
    if payload.get('operation') == 'report' and payload.get('is_anonim', False):
        return 0
    return int(payload['author_tg_id'])


class QuestionModerationCall(BaseCall, prefix='qm3', full_name='question_moderation'):
    action: str
    field: str = ''
    is_check: bool = False


class QuestionAutoCreateBlockCall(BaseCall, prefix='qacb', full_name='question_auto_create_block'):
    is_check: bool = False
    blocked: bool


class PendingQuestionsRefreshCall(BaseCall, prefix='pqr', full_name='pending_questions_refresh'):
    is_check: bool = False
    operation: str = ''


class PendingQuestionsPageCall(PendingQuestionsRefreshCall, prefix='pqp', full_name='pending_questions_page'):
    page: int
    refresh: bool = False


class QuestionPageCall(PageCall, prefix='qp', full_name='question_page'):
    pass


class PendingAuthorsCall(BaseCall, prefix='pqa', full_name='pending_authors'):
    operation: str
    author: int = 0
    page: int = 0
    mode: str = 'list'


class PendingRandomCall(BaseCall, prefix='pqrand', full_name='pending_random'):
    operation: str = ''
    author: int = 0
    page: int = 0


class PendingModerationOpenCall(BaseCall, prefix='pmo', full_name='pending_moderation_open'):
    is_check: bool = False
    message_id: int
    operation: str
    page: int = 0
    filtered: bool = False


class PendingOwnCall(BaseCall, prefix='pqo', full_name='pending_own'):
    action: str
    message_id: int
    page: int = 0
    field: str = ''

class QuestionEditDraftCall(BaseCall, prefix='qed', full_name='question_edit_draft'):
    edit_ref: str
    action: str
    field: str = ''


class ReceivedReportsCall(BaseCall, prefix='qrr', full_name='received_reports'):
    page: int = 0
    message_id: int = 0
