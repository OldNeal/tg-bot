from __future__ import annotations

import inspect
import typing
import decimal
import enum

import pydantic

from clientele.schemas import ListResponse  # noqa

class AnswerActivityPoints(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    activity_points: int = 0
    get_activity_points: int = 0


class AnswerActivityPointsGlobalLimitReset(pydantic.BaseModel):
    deleted: int = 0


class AnswerActivityPointsLimit(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    used: int = 0
    limit: int = 0
    remaining: int = 0
    ttl: int = 0
    points_per_message: int = 0


class AnswerActivityPointsLimitReset(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    activity_points: int = 0


class AnswerAllGAInfo(pydantic.BaseModel):
    gas: list["AnswerGAInfo"] | None
    page: typing.Union["Page", None]
    count: int = 0


class AnswerAllGroupInfo(pydantic.BaseModel):
    groups: list[str]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerAllNewsPaperInfo(pydantic.BaseModel):
    search_value: typing.Optional[str | None] = None
    news_papers: list["NewsPaperInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerAllOrganInfo(pydantic.BaseModel):
    search_value: typing.Optional[str | None] = None
    organs: list["OrganInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerAllPathInfo(pydantic.BaseModel):
    paths: list["AnswerPathInfo"] | None
    page: typing.Union["Page", None]
    count: int = 0


class AnswerAllQuestions(pydantic.BaseModel):
    questions: list["QuestionSummary"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerAllSeqInfo(pydantic.BaseModel):
    seqs: list["AnswerSeqInfo"] | None
    page: typing.Union["Page", None]
    count: int = 0


class AnswerAllStats(pydantic.BaseModel):
    users: int
    tg_users: int
    beyonders: int
    members: int
    organs: int
    paths: int
    gas: int
    news_papers: int
    questions: int
    activity_points_all_time: int


class AnswerBaseInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    beyonder: typing.Optional[typing.Union["BeyonderInfo", None]] = None
    member: typing.Optional[typing.Union["MemberInfo", None]] = None


class AnswerBeyonderInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    beyonder: typing.Optional[typing.Union["BeyonderInfo", None]] = None
    points: typing.Optional[typing.Union["Points", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerBeyonderList(pydantic.BaseModel):
    path: "AnswerPathInfo"
    ga: typing.Optional[typing.Union["AnswerBeyonderInfo", None]] = None
    beyonders: list["AnswerBeyonderInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerBeyonderSistemInfo(pydantic.BaseModel):
    get_activity_points_limit: int
    sequences: list["SequenceInfo"]


class AnswerBody(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None


class AnswerGAFullInfo(pydantic.BaseModel):
    group: str
    name: str
    ga_id: int
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    paths: list["AnswerPathInfo"]


class AnswerGAInfo(pydantic.BaseModel):
    group: str
    name: str
    ga_id: int
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None


class AnswerGASearchInfo(pydantic.BaseModel):
    search_value: str | None
    gas: list["AnswerGAInfo"] | None
    page: typing.Union["Page", None]
    count: int = 0


class AnswerGroupInfo(pydantic.BaseModel):
    group_name: str
    gas: list["AnswerGAInfo"]


class AnswerInventory(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    items: list["ItemInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerItemChange(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    item: "ItemInfo"


class AnswerItems(pydantic.BaseModel):
    items: list["ItemInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerLogFileNames(pydantic.BaseModel):
    names: list[str]


class AnswerMain(pydantic.BaseModel):
    message: str
    version: str


class AnswerMemberInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    member: typing.Optional[typing.Union["MemberInfo", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerMyQuestions(pydantic.BaseModel):
    questions: list["Question"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerNewsPaperGive(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None


class AnswerNewsPaperInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    news_paper: "NewsPaperInfo"
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerNewsPaperInfoDescription(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    id: int
    name: str
    description: typing.Optional[str | None] = None


class AnswerNewsPaperInfoReaders(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    id: int
    name: str
    readers: list["AnswerReaderInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerNewsPaperSetting(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    settings: "OrganSettingValidate"


class AnswerNewsPaperSettingValues(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    values: dict[str, typing.Any]


class AnswerOrganGive(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None


class AnswerOrganInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    organ: "OrganInfo"
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerOrganInfoDescription(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    id: int
    name: str
    description: typing.Optional[str | None] = None


class AnswerOrganInfoMembers(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    id: int
    name: str
    members: list["AnswerMemberInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerOrganSetting(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    settings: "OrganSettingValidate"


class AnswerOrganSettingValues(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    values: dict[str, typing.Any]


class AnswerPathFullInfo(pydantic.BaseModel):
    group: str
    name: str
    path_id: int
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    ga: "AnswerGAInfo"
    seqs: list["AnswerSeqInfo"]


class AnswerPathInfo(pydantic.BaseModel):
    group: str
    name: str
    path_id: int
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None


class AnswerPathSearchInfo(pydantic.BaseModel):
    search_value: str | None
    paths: list["AnswerPathInfo"] | None
    page: typing.Union["Page", None]
    count: int = 0


class AnswerPromoCodeActivation(pydantic.BaseModel):
    promo_code: "PromoCodeInfo"
    items: list["ItemInfo"]
    activation_count: int
    last_activated_at: str


class AnswerPromoCodeExists(pydantic.BaseModel):
    exists: bool


class AnswerPromoCodes(pydantic.BaseModel):
    items: list["PromoCodeInfo"]
    has_next: bool
    count: int = 0
    page: typing.Optional[typing.Union["Page", None]] = None
    per_page: int = 5


class AnswerQuestion(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    question: "Question"
    activity_points: int = 0


class AnswerQuestionAnswer(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    answer_id: int
    is_correct: bool
    question: "Question"
    activity_points: int = 0


class AnswerQuestionLimit(pydantic.BaseModel):
    used: int = 0
    limit: int = 0
    remaining: int = 0
    ttl: int = 0


class AnswerQuestionSearch(pydantic.BaseModel):
    questions: list["QuestionSummary"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0
    search_value: str


class AnswerQuestionStatistics(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    question_id: int
    difficulty: int
    tags: typing.Optional[list[str]] = None
    answers: list["QuestionAnswerStatistics"]
    statistics: "UserQuestionStatistics"


class AnswerRandomQuestion(pydantic.BaseModel):
    question: "Question"


class AnswerReaderInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    reader: typing.Optional[typing.Union["ReaderInfo", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerRedactSeq(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    old: typing.Optional[typing.Union["Sequence", None]] = None
    new: typing.Optional[typing.Union["Sequence", None]] = None
    operation: str


class AnswerRedactTitul(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    new_titul: typing.Optional[str | None] = None
    old_titul: typing.Optional[str | None] = None


class AnswerSeqFullInfo(pydantic.BaseModel):
    number: int
    name: str
    path_id: int
    seq_id: int
    path_name: typing.Optional[str | None] = None


class AnswerSeqInfo(pydantic.BaseModel):
    number: int
    name: str
    path_id: int
    seq_id: int


class AnswerSeqSearchInfo(pydantic.BaseModel):
    search_value: str | None
    seqs: list["AnswerSeqInfo"] | None
    page: typing.Union["Page", None]
    count: int = 0


class AnswerStudyMethodAction(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    beyonder: typing.Optional[typing.Union["BeyonderInfo", None]] = None
    points: typing.Optional[typing.Union["Points", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None
    time: "TimeRedact"


class AnswerTimeInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    beyonder: typing.Optional[typing.Union["BeyonderInfo", None]] = None
    points: typing.Optional[typing.Union["Points", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None
    next_upseq: str | None
    last_upseq: str
    total_seconds: float | None
    is_upseq: bool = True


class AnswerTimeRedact(pydantic.BaseModel):
    old_time: str
    new_time: str
    seconds: int
    operator: str
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None


class AnswerTimeReplace(pydantic.BaseModel):
    old_time: str
    new_time: str
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None


class AnswerUserBody(pydantic.BaseModel):
    user_id: int
    name: typing.Optional[str | None] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    setting: "UserSettingValidate"
    telegram: typing.Optional[typing.Union["TelegramBody", None]] = None


class AnswerUserQuestionStatistics(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    statistics: "UserQuestionStatistics"


class AnswerUserSetting(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    settings: "OrganSettingValidate"


class AnswerUserSettingValues(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    values: dict[str, typing.Any]


class AnswerUsersBody(pydantic.BaseModel):
    search_value: typing.Optional[str | int | None] = None
    users: list["AnswerUserBody"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class BaseExceptionResponse(pydantic.BaseModel):
    message: str
    status_code: int
    headers: typing.Optional[dict[str, typing.Any] | None] = None
    content: typing.Optional[typing.Any] = None
    kwargs: dict[str, typing.Any] = {}


class BeyonderInfo(pydantic.BaseModel):
    path_name: str | None
    seq: int | None
    seq_name: str | None
    emodzi: str | None
    custom_emodzi_id: str | None


class ForButtons(pydantic.BaseModel):
    is_member: bool = False
    is_reader: bool = False
    organ_id: int | None
    news_paper_id: int | None
    is_redact_setting: bool = False
    is_redact_rank: bool = False
    is_redact_titul: bool = False
    is_kick: bool = False
    is_capture: bool = False
    is_give: bool = False
    is_news: bool = False
    is_delete: bool = False


class HTTPValidationError(pydantic.BaseModel):
    detail: list["ValidationError"]


class InventoryStackInfo(pydantic.BaseModel):
    id: int
    quantity: int


class ItemInfo(pydantic.BaseModel):
    item_id: int
    name: str
    tag: str
    hash: str
    description: typing.Optional[str | None] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    data: dict[str, typing.Any]
    quantity: typing.Optional[int | None] = None
    stacks: typing.Optional[list["InventoryStackInfo"] | None] = None


class MemberInfo(pydantic.BaseModel):
    titul: str | None
    organ_name: str | None
    organ_id: int | None
    rank: int | None
    rank_name: str | None
    login_at: str | None


class NewsPaperInfo(pydantic.BaseModel):
    id: int
    name: str
    owner: typing.Optional[typing.Union["AnswerReaderInfo", None]] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    reader_counts: int = 0


class OrganInfo(pydantic.BaseModel):
    id: int
    name: str
    owner: typing.Optional[typing.Union["AnswerMemberInfo", None]] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    member_counts: int = 0
    created_at: str


class OrganSettingDefault(pydantic.BaseModel):
    parametr: str | None
    group: str | None
    is_all: bool = False


class OrganSettingValidate(pydantic.BaseModel):
    groups: list["SettingGroupValidate"]


class Page(pydantic.BaseModel):
    number: int
    max: int


class Point(pydantic.BaseModel):
    old: typing.Optional[int | None] = None
    new: int


class Points(pydantic.BaseModel):
    study_points: "Point"
    activity_points: "Point"
    rsp: int
    study_method_action: float


class PromoCodeInfo(pydantic.BaseModel):
    id: int
    code: str
    owner_id: int | None
    total_activation_limit: int | None
    user_activation_limit: int | None
    activation_cooldown_seconds: int
    total_activation_count: int
    items: list["PromoCodeItemInfo"]


class PromoCodeItemInfo(pydantic.BaseModel):
    sketch_id: int
    quantity: int
    data: dict[str, typing.Any]


class PromoCodeReward(pydantic.BaseModel):
    item_id: int
    quantity: int


class QueryBody(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False


class QueryItemChange(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    purpose_user_id: int
    item_id: int
    quantity: int = 1


class QueryItemTransfer(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    purpose_user_id: int
    item_id: int
    quantity: int = 1


class QueryNewsPaperSetting(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    parametrs: dict[str, typing.Any]


class QueryNewsPaperSettingDefault(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    to_default: "OrganSettingDefault"


class QueryOrganSetting(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    parametrs: dict[str, typing.Any]


class QueryOrganSettingDefault(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    to_default: "OrganSettingDefault"


class QueryPromoCodeActivate(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    code: str


class QueryPromoCodeCreate(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    code: str
    items: list["PromoCodeReward"]
    total_activation_limit: int = 1
    user_activation_limit: int | None = 1
    activation_cooldown_seconds: int = 0


class QueryPromoCodeExists(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    code: str


class QueryPromoCodeSettings(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    total_activation_limit: typing.Optional[int | None] = None
    user_activation_limit: typing.Optional[int | None] = None
    activation_cooldown_seconds: typing.Optional[int | None] = None


class QueryQuestionCreate(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    purpose_user_id: typing.Optional[int | None] = None
    question: "QuestionCreate"


class QueryQuestionUpdate(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    question: "QuestionUpdate"


class QueryUserSetting(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    parametrs: dict[str, typing.Any]


class QueryUserSettingDefault(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    to_default: "UserSettingDefault"


class QueryUserUpdate(pydantic.BaseModel):
    user_id: int
    is_admin: bool = False
    telegram: typing.Optional[typing.Union["TelegramBody", None]] = None


class Question(pydantic.BaseModel):
    body: str
    description: typing.Optional[str | None] = None
    difficulty: int = 1
    tags: typing.Optional[list[str]] = None
    question_id: int
    answers: list["QuestionAnswer"]


class QuestionAnswer(pydantic.BaseModel):
    answer_id: int
    body: str
    is_correct: typing.Optional[bool | None] = None


class QuestionAnswerStatistics(pydantic.BaseModel):
    answer_id: int
    body: str
    is_correct: typing.Optional[bool | None] = None
    count: int


class QuestionAnswerUpdate(pydantic.BaseModel):
    answer_id: typing.Optional[int | None] = None
    body: str
    is_correct: bool


class QuestionCreate(pydantic.BaseModel):
    body: str
    description: typing.Optional[str | None] = None
    difficulty: int = 1
    tags: typing.Optional[list[str]] = None
    correct_answers: list[str]
    incorrect_answers: list[str]


class QuestionSummary(pydantic.BaseModel):
    body: str
    description: typing.Optional[str | None] = None
    difficulty: int = 1
    tags: typing.Optional[list[str]] = None
    question_id: int
    total_answers: int


class QuestionUpdate(pydantic.BaseModel):
    question_id: int
    name: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    difficulty: typing.Optional[int | None] = None
    tags: typing.Optional[list[str] | None] = None
    is_hidden: typing.Optional[bool | None] = None
    answers: typing.Optional[list["QuestionAnswerUpdate"] | None] = None


class ReaderInfo(pydantic.BaseModel):
    news_paper_name: str | None
    news_paper_id: int | None
    rank: int | None
    rank_name: str | None


class Sequence(pydantic.BaseModel):
    seq: str
    number: int
    path: str
    path_id: int
    ga_id: int
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None


class SequenceInfo(pydantic.BaseModel):
    number: int
    days: int
    rsp_factor: int
    rsp: int
    total_seconds: int


class SettingDependency(pydantic.BaseModel):
    tag: str
    operator: str = 'equals'
    value: typing.Any
    description: typing.Optional[str | None] = None


class SettingGroupValidate(pydantic.BaseModel):
    tag: str
    name: str
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    parametrs: list["SettingParametrValidate"]


class SettingParametrMetadata(pydantic.BaseModel):
    tag: str
    name: str
    group: str
    type_: str = pydantic.Field(alias="type")
    value_type: typing.Optional[str | None] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    is_redact: bool
    is_hidden: bool
    resettable: bool
    choises: typing.Optional[dict[str, typing.Any] | None] = None
    allowed_values: typing.Optional[list[typing.Any] | None] = None
    min_value: typing.Optional[int | float | None] = None
    max_value: typing.Optional[int | float | None] = None
    min_length: typing.Optional[int | None] = None
    max_length: typing.Optional[int | None] = None
    pattern: typing.Optional[str | None] = None
    key_min_value: typing.Optional[int | float | None] = None
    key_max_value: typing.Optional[int | float | None] = None
    depends_on: typing.Optional[list["SettingDependency"] | None] = None
    subparameters: typing.Optional[list["SettingSubparameterMetadata"] | None] = None

    model_config = pydantic.ConfigDict(populate_by_name=True)


class SettingParametrValidate(pydantic.BaseModel):
    tag: str
    name: str
    group: str
    type_: str = pydantic.Field(alias="type")
    value_type: typing.Optional[str | None] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    is_redact: bool
    is_hidden: bool
    resettable: bool
    choises: typing.Optional[dict[str, typing.Any] | None] = None
    allowed_values: typing.Optional[list[typing.Any] | None] = None
    min_value: typing.Optional[int | float | None] = None
    max_value: typing.Optional[int | float | None] = None
    min_length: typing.Optional[int | None] = None
    max_length: typing.Optional[int | None] = None
    pattern: typing.Optional[str | None] = None
    key_min_value: typing.Optional[int | float | None] = None
    key_max_value: typing.Optional[int | float | None] = None
    depends_on: typing.Optional[list["SettingDependency"] | None] = None
    subparameters: typing.Optional[list["SettingSubparameterValidate"] | None] = None
    value: typing.Any
    default_value: typing.Any
    is_default_value: bool

    model_config = pydantic.ConfigDict(populate_by_name=True)


class SettingSubparameterMetadata(pydantic.BaseModel):
    tag: str
    name: str
    type_: str = pydantic.Field(default='str', alias="type")
    default_value: typing.Optional[typing.Any] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    is_redact: bool = True
    is_hidden: bool = False
    min_length: typing.Optional[int | None] = None
    max_length: typing.Optional[int | None] = None
    pattern: typing.Optional[str | None] = None

    model_config = pydantic.ConfigDict(populate_by_name=True)


class SettingSubparameterValidate(pydantic.BaseModel):
    tag: str
    name: str
    type_: str = pydantic.Field(default='str', alias="type")
    default_value: typing.Optional[typing.Any] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    is_redact: bool = True
    is_hidden: bool = False
    min_length: typing.Optional[int | None] = None
    max_length: typing.Optional[int | None] = None
    pattern: typing.Optional[str | None] = None
    value: typing.Any
    is_default_value: bool

    model_config = pydantic.ConfigDict(populate_by_name=True)


class TelegramBody(pydantic.BaseModel):
    tg_id: int
    username: typing.Optional[str | None] = None
    fullname: typing.Optional[str | None] = None


class TimeRedact(pydantic.BaseModel):
    old_time: str
    new_time: str
    seconds: int
    operator: str


class UserQuestionStatistics(pydantic.BaseModel):
    total: int
    correct: int
    incorrect: int
    accuracy: float


class UserSettingDefault(pydantic.BaseModel):
    parametr: str | None
    group: str | None
    is_all: bool = False


class UserSettingValidate(pydantic.BaseModel):
    hidden_top: bool
    get_notify: bool
    notify_activity_points: bool = True
    notify_item_give: bool = True
    notify_item_take: bool = True
    notify_item_transfer: bool = True
    notify_organ: bool = True
    notify_platform: str
    notify_type: str
    use_ephemeral_message: bool
    use_rich_message: bool = True
    is_ephemeral: bool = False
    is_send_to_private: bool = False


class ValidationError(pydantic.BaseModel):
    loc: list[str | int]
    msg: str
    type_: str = pydantic.Field(alias="type")
    input: typing.Optional[typing.Any] = None
    ctx: typing.Optional[dict[str, typing.Any]] = None

    model_config = pydantic.ConfigDict(populate_by_name=True)


class AppValidateApiNewspaperAnswerredactrank(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    news_paper: "NewsPaperInfo"
    new_rank: int
    old_rank: int


class AppValidateApiOrganAnswerredactrank(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    new_rank: int
    old_rank: int


class ResponseOrganDeleteOrganDeletePatch(pydantic.BaseModel):
    pass

class ResponseQuestionDeletePlayerQuestionDeletePatch(pydantic.BaseModel):
    pass

class ResponseNewsPaperDeleteNewspaperDeletePatch(pydantic.BaseModel):
    pass

class LogsFileGet200Response(pydantic.BaseModel):
    pass

def get_subclasses_from_same_file() -> list[typing.Type[pydantic.BaseModel]]:
    """
    Due to how Python declares classes in a module,
    we need to update_forward_refs for all the schemas generated
    here in the situation where there are nested classes.
    """
    calling_frame = inspect.currentframe()
    if not calling_frame:
        return []
    else:
        calling_frame = calling_frame.f_back
    module = inspect.getmodule(calling_frame)

    subclasses = []
    for _, c in inspect.getmembers(module):
        if inspect.isclass(c) and issubclass(c, pydantic.BaseModel) and c != pydantic.BaseModel:
            subclasses.append(c)

    return subclasses


subclasses: list[typing.Type[pydantic.BaseModel]] = get_subclasses_from_same_file()
for c in subclasses:
    c.model_rebuild()