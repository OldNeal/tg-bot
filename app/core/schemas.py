from __future__ import annotations

import inspect
import typing
import decimal
import datetime
import enum

import pydantic

from clientele.schemas import ListResponse  # noqa

class PingResponse(pydantic.BaseModel):
    ping_ms: int = pydantic.Field(ge=0)


class BuffSource(pydantic.BaseModel):
    scope: typing.Literal['personal', 'organization', 'chat', 'global', 'system']
    source: str
    source_description: str | None = None
    bonus: str
    expires_at: str | None
    remaining_uses: int | None
    status: str


class BuffInfo(pydantic.BaseModel):
    definition: str
    name: str
    description: str
    kind: typing.Literal['buff', 'debuff']
    condition: str | None
    bonus: str
    sources: list[BuffSource]


class BuffPage(pydantic.BaseModel):
    page: int
    pages: int
    items: list[BuffInfo]


class BuffCatalogEntry(pydantic.BaseModel):
    definition: str
    name: str
    kind: typing.Literal['buff', 'debuff']
    description: str
    condition: str | None = None
    default_bonus: str = ''
    scopes: list[str] | None = None


class ResponseAdminBuffCatalogAdminBuffsCatalogGet(pydantic.RootModel[list[BuffCatalogEntry]]):
    pass


class BuffGrantInput(pydantic.BaseModel):
    definition: str
    scope: typing.Literal['personal', 'organization', 'chat', 'server', 'global']
    target_id: int | None = None
    source: str
    magnitude: float | None = None
    duration_seconds: int | None = None
    uses: int | None = None


class BuffGrantInfo(pydantic.BaseModel):
    id: int
    definition: str
    scope: typing.Literal['personal', 'organization', 'chat', 'server', 'global']
    target_id: int | None
    source: str
    magnitude: float
    expires_at: str | None
    remaining_uses: int | None
    revoked_at: str | None
    actor_id: int | None
    status: str


class BuffGrantPage(pydantic.BaseModel):
    page: int
    pages: int
    items: list[BuffGrantInfo]


class ActionInfo(pydantic.BaseModel):
    code: str
    source: typing.Literal['default', 'ability', 'item']
    name: str
    description: str
    available: bool
    reason: str | None = None
    price: int | None = None
    min_points: int | None = None
    item_id: int | None = None
    stack_id: int | None = None
    quantity: int | None = None
    arguments: dict[str, typing.Any] = pydantic.Field(default_factory=dict)


class ActionList(pydantic.RootModel[list[ActionInfo]]):
    pass


class QueryAction(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra='forbid')

    code: str = pydantic.Field(min_length=1, max_length=100)
    points: int | None = pydantic.Field(default=None, strict=True, ge=0)
    item: QueryItemUse | None = None


class AnswerAbilityBuff(pydantic.BaseModel):
    buff: BuffGrantInfo
    spent: int
    activity_points: int


class AnswerAction(pydantic.BaseModel):
    code: str
    source: typing.Literal['default', 'ability', 'item']
    result: AnswerMeditation | AnswerStudyMethodAction | AnswerItemChange | AnswerAbilityBuff


class AccountLinkResponse(pydantic.BaseModel):
    request_id: str
    status: str
    expires_at: str
    initiator_platform: str
    initiator_user_id: int
    recipient_user_id: int


class AchievementBalance(pydantic.BaseModel):
    balance: int = 0
    total_earned: int = 0
    total_spent: int = 0


class AchievementCatalogEntry(pydantic.BaseModel):
    code: str
    name: str
    emodzi: str
    custom_emodzi_id: typing.Optional[str | None] = None
    description: str
    rarity: "AchievementRarity"
    points: int
    points_item: typing.Optional[typing.Union["ItemInfo", None]] = None
    metric: str
    threshold: int
    resource_reward: typing.Optional[typing.Union["ResourceReward", None]] = None
    additional_rewards: typing.Optional[list["ResourceReward"]] = None


class AchievementProgress(pydantic.BaseModel):
    code: str
    name: str
    emodzi: str
    custom_emodzi_id: typing.Optional[str | None] = None
    description: str
    rarity: "AchievementRarity"
    points: int
    points_item: typing.Optional[typing.Union["ItemInfo", None]] = None
    metric: str
    threshold: int
    resource_reward: typing.Optional[typing.Union["ResourceReward", None]] = None
    additional_rewards: typing.Optional[list["ResourceReward"]] = None
    current_value: int
    earned_at: typing.Optional[str | None] = None
    earned_points: typing.Optional[int | None] = None
    showcase_position: typing.Optional[int | None] = None


class AchievementRarity(str, enum.Enum):
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"
    MYTHICAL = "mythical"
    TRANSCENDENT = "transcendent"


class AchievementSeriesPage(pydantic.BaseModel):
    series: list[list["AchievementProgress"]]
    templates: list[str | None]
    page: int
    pages: int


class AchievementShowcase(pydantic.BaseModel):
    codes: list[str]


class AchievementStatistics(pydantic.BaseModel):
    earned: int
    total: int
    earned_by_rarity: dict[str, typing.Any]


class AdvancementEntry(pydantic.BaseModel):
    id: int
    user_id: int
    occurred_at: str
    old: typing.Union["Sequence", None]
    new: typing.Union["Sequence", None]
    operation: str
    is_admin: bool
    manual: bool
    note: str | None


class AdvancementHistory(pydantic.BaseModel):
    entries: list["AdvancementEntry"]
    total: int


class AdvancementRestoreResult(pydantic.BaseModel):
    restored: int


class AdvancementSequenceInput(pydantic.BaseModel):
    path_id: int
    number: int


class AnswerActivityPoints(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    activity_points: int = 0
    get_activity_points: int = 0


class AnswerActivityPointsGlobalLimitReset(pydantic.BaseModel):
    deleted: int = 0


class AnswerActivityPointsLimit(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    used: int = 0
    limit: int = 0
    remaining: int = 0
    ttl: int = 0
    points_per_message: int = 0


class AnswerActivityPointsLimitReset(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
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
    ds_users: int
    beyonders: int
    members: int
    organs: int
    paths: int
    gas: int
    news_papers: int
    questions: int
    activity_points_all_time: int


class MadnessInfo(pydantic.BaseModel):
    stage: str | None = None
    effects: list[str] = pydantic.Field(default_factory=list)
    points: int
    threshold: int | None
    daily_growth: int
    daily_bonus: int
    daily_calming: int
    meditation_price: int
    protected_until: str | None


class AnswerMeditation(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: "AnswerUserBody | None" = None
    chat: "AnswerChatBody | None" = None
    madness: MadnessInfo
    removed: int
    spent: int
    activity_points: int


class AnswerBeyonderInfo(pydantic.BaseModel):
    madness: MadnessInfo | None = None
    activity_points: int | None = None
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    beyonder: typing.Optional[typing.Union["BeyonderInfo", None]] = None
    points: typing.Optional[typing.Union["Points", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerBeyonderList(pydantic.BaseModel):
    path: "AnswerPathInfo"
    ga: typing.Optional[typing.Union["AnswerBeyonderInfo", None]] = None
    beyonders: list["AnswerBeyonderInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerSequenceBeyonders(pydantic.BaseModel):
    beyonders: list["AnswerBeyonderInfo"]
    count: int
    page: "Page"


class AnswerBeyonderSistemInfo(pydantic.BaseModel):
    get_activity_points_limit: int
    sequences: list["SequenceInfo"]


class AnswerBody(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None


class AnswerChatBody(pydantic.BaseModel):
    chat_id: int
    owner_id: typing.Optional[int | None] = None
    is_ban: bool
    telegram: typing.Optional[typing.Union["TelegramChatBody", None]] = None
    settings: "ChatSettingValidate"


class AnswerChatSetting(pydantic.BaseModel):
    chat: "AnswerChatBody"
    settings: "OrganSettingValidate"


class AnswerChatSettingValues(pydantic.BaseModel):
    chat: "AnswerChatBody"
    values: dict[str, typing.Any]


class AnswerDiscordServerBody(pydantic.BaseModel):
    server_id: int
    discord: "DiscordServerBody"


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
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    items: list["ItemInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerItemChange(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    item: "ItemInfo"


class AnswerItems(pydantic.BaseModel):
    items: list["ItemInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerLLMLimit(pydantic.BaseModel):
    used: int | None
    limit: int | None
    remaining: int | None
    ttl: int | None
    unlimited: bool


class AnswerLLMChat(pydantic.BaseModel):
    content: str


class AnswerLLMJson(pydantic.BaseModel):
    content: typing.Any


class AnswerLLMModels(pydantic.BaseModel):
    models: list[dict[str, typing.Any]]


class AnswerLeaderboard(pydantic.BaseModel):
    entries: list["LeaderboardEntry"]
    personal: typing.Optional[typing.Union["LeaderboardEntry", None]] = None
    gap: typing.Optional[float | None] = None
    period_start: typing.Optional[str | None] = None
    period_end: typing.Optional[str | None] = None


class AnswerLogFileNames(pydantic.BaseModel):
    names: list[str]


class AnswerMain(pydantic.BaseModel):
    message: str
    version: str


class AnswerMemberInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    member: typing.Optional[typing.Union["MemberInfo", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerMetricsRestore(pydantic.BaseModel):
    status: str


class AnswerMyQuestions(pydantic.BaseModel):
    questions: list["Question"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerNewsPaperGive(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None


class AnswerNewsPaperInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    news_paper: "NewsPaperInfo"
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerNewsPaperInfoDescription(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    id: int
    name: str
    description: typing.Optional[str | None] = None


class AnswerNewsPaperInfoReaders(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    id: int
    name: str
    readers: list["AnswerReaderInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerNewsPaperSetting(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    settings: "OrganSettingValidate"


class AnswerNewsPaperSettingValues(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    values: dict[str, typing.Any]


class AnswerOrganAnnouncement(pydantic.BaseModel):
    queued_recipients: int


class AnswerOrganAnnouncementAccess(pydantic.BaseModel):
    can_send: bool


class AnswerOrganApplications(pydantic.BaseModel):
    applications: list["OrganApplication"]
    page: "Page"
    count: int


class AnswerOrganChronicle(pydantic.BaseModel):
    organ_id: int
    events: list["OrganEvent"]
    page: "Page"
    count: int


class AnswerOrganGive(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None


class AnswerOrganInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    organ: "OrganInfo"
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerOrganInfoDescription(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    id: int
    name: str
    description: typing.Optional[str | None] = None


class AnswerOrganInfoMembers(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    id: int
    name: str
    members: list["AnswerMemberInfo"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0


class AnswerOrganInvitations(pydantic.BaseModel):
    invitations: list["OrganInvitation"]
    page: "Page"
    count: int


class AnswerOrganSetting(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    settings: "OrganSettingValidate"


class AnswerOrganSettingValues(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    values: dict[str, typing.Any]


class AnswerPathFullInfo(pydantic.BaseModel):
    for_buttons: "ForButtons | None" = None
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


class AnswerProfileInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    beyonder: typing.Optional[typing.Union["BeyonderInfo", None]] = None
    member: typing.Optional[typing.Union["MemberInfo", None]] = None
    achievements: typing.Optional[list["ProfileAchievement"]] = None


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
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    question: "Question"
    activity_points: int = 0


class AnswerQuestionAnswer(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    answer_id: int
    is_correct: bool
    question: "Question"
    activity_points: int = 0
    player_rating: typing.Optional[typing.Union["RatingInfo", None]] = None


class AnswerQuestionLimit(pydantic.BaseModel):
    used: int = 0
    limit: int = 0
    remaining: int = 0
    ttl: int = 0
    correct_answer_reward: int = 0


class SimilarQuestion(pydantic.BaseModel):
    question_id: int
    body: str
    similarity: float
    method: typing.Optional[typing.Literal['ai', 'math']] = None


class AnswerSimilarQuestions(pydantic.BaseModel):
    search_value: str
    questions: list[SimilarQuestion]
    ai_used: bool = False


class AnswerQuestionSearch(pydantic.BaseModel):
    questions: list["QuestionSummary"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0
    search_value: str


class AnswerQuestionAuthor(pydantic.BaseModel):
    author_user_id: int
    author_tg_id: int | None = None


class AnswerQuestionAuthorCount(pydantic.BaseModel):
    author_user_id: int
    count: int


class AnswerQuestionStatistics(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    question_id: int
    is_hidden: typing.Optional[bool] = None
    tags: typing.Optional[list[str]] = None
    answers: list["QuestionAnswerStatistics"]
    statistics: "UserQuestionStatistics"


class AnswerRandomQuestion(pydantic.BaseModel):
    question: "Question"


class AnswerReaderInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    reader: typing.Optional[typing.Union["ReaderInfo", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None


class AnswerRedactSeq(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    old: typing.Optional[typing.Union["Sequence", None]] = None
    new: typing.Optional[typing.Union["Sequence", None]] = None
    operation: str


class AnswerRedactTitul(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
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


class AnswerSettingGroupMetadata(pydantic.BaseModel):
    tag: str
    name: str
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    parametrs: list["SettingParametrMetadata"]


class AnswerSettingGroups(pydantic.BaseModel):
    groups: list["SettingGroupMetadata"]


class AnswerSettingTypeMetadata(pydantic.BaseModel):
    type_: str = pydantic.Field(alias="type")
    type_info: "SettingTypeMetadata"
    groups: dict[str, typing.Any]
    parametrs: dict[str, typing.Any]

    model_config = pydantic.ConfigDict(populate_by_name=True)


class AnswerSettingTypes(pydantic.BaseModel):
    types: list[str]
    type_info: dict[str, typing.Any]


class AnswerSettingsMetadata(pydantic.BaseModel):
    groups: dict[str, typing.Any]
    types: dict[str, typing.Any]
    type_info: dict[str, typing.Any]


class AnswerStudyMethodAction(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    beyonder: typing.Optional[typing.Union["BeyonderInfo", None]] = None
    points: typing.Optional[typing.Union["Points", None]] = None
    for_buttons: typing.Optional[typing.Union["ForButtons", None]] = None
    time: "TimeRedact"


class AnswerTimeInfo(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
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
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None


class AnswerTimeReplace(pydantic.BaseModel):
    old_time: str
    new_time: str
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None


class AnswerUserBody(pydantic.BaseModel):
    user_id: int
    name: typing.Optional[str | None] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    setting: "UserSettingValidate"
    telegram: typing.Optional[typing.Union["TelegramBody", None]] = None
    discord: typing.Optional[typing.Union["DiscordBody", None]] = None


class AnswerUserQuestionStatistics(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    statistics: "UserQuestionStatistics"
    rating: typing.Optional[typing.Union["RatingInfo", None]] = None


class AnswerUserSetting(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    settings: "OrganSettingValidate"


class AnswerUserSettingValues(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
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


class ChatSettingDefault(pydantic.BaseModel):
    parametr: str | None
    group: str | None
    is_all: bool = False


class ChatSettingValidate(pydantic.BaseModel):
    redact_setting: str = 'admin'
    auto_delete_messages: bool = False
    message_ttl_minutes: int | None


class ConfirmDiscordAccountLink(pydantic.BaseModel):
    accept_deletion: typing.Literal[True]
    code: typing.Optional[str | None] = None


class ConfirmTelegramAccountLink(pydantic.BaseModel):
    accept_deletion: typing.Literal[True]
    code: typing.Optional[str | None] = None


class CreateAccountLink(pydantic.BaseModel):
    discord_id: int | None = None
    telegram_id: int | None = None


class CreateAdvancement(pydantic.BaseModel):
    occurred_at: str
    old: typing.Optional[typing.Union["AdvancementSequenceInput", None]] = None
    new: typing.Optional[typing.Union["AdvancementSequenceInput", None]] = None
    note: typing.Optional[str | None] = None


class CurrentAccountLink(pydantic.BaseModel):
    request: typing.Union["AccountLinkResponse", None]


class DiscordBody(pydantic.BaseModel):
    ds_id: int
    username: str
    global_name: typing.Optional[str | None] = None


class DiscordServerBody(pydantic.BaseModel):
    ds_id: int
    name: str


class ForButtons(pydantic.BaseModel):
    is_beyonder: bool = False
    path_id: int | None = None
    can_upseq: bool = False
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
    is_invite: bool = False
    is_organ_invitation_list: bool = False
    is_join_organ: bool | None
    is_apply: bool = False
    is_review_application: bool = False
    is_send_announcement: bool = False
    is_manage_warehouse: bool = False
    is_manage_warehouse_access: bool = False


class HTTPValidationError(pydantic.BaseModel):
    detail: list["ValidationError"]


class InventoryStackInfo(pydantic.BaseModel):
    id: int
    quantity: int
    data: dict[str, typing.Any]


class ItemParameters(pydantic.BaseModel):
    transferable: bool = True
    player_transfer_allowed: bool = True
    usable: bool = True
    consumable: bool = True
    stackable: bool = True
    cooldown_seconds: int = 0
    warehouse_deposit_allowed: bool = True
    promocode_allowed: bool = True


class OfferParameters(pydantic.BaseModel):
    allow_multiple: bool = True


class ItemInfo(pydantic.BaseModel):
    item_id: int
    name: str
    tag: str
    hash: str
    description: typing.Optional[str | None] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    data: dict[str, typing.Any]
    actions: dict[str, typing.Any]
    parameters: ItemParameters = pydantic.Field(default_factory=ItemParameters)
    quantity: typing.Optional[int | None] = None
    stacks: typing.Optional[list["InventoryStackInfo"] | None] = None


class JsonValue(pydantic.BaseModel):
    pass

class LLMMessage(pydantic.BaseModel):
    role: str
    content: str


class LeaderboardEntry(pydantic.BaseModel):
    entity_id: int
    name: str
    rank: int
    score: float
    count: typing.Optional[int | None] = None
    total: typing.Optional[int | None] = None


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


class OrganApplication(pydantic.BaseModel):
    application_id: str
    organ_id: int
    organ_name: str
    applicant_user_id: int
    expires_at: str


class OrganChronicleRestoreResult(pydantic.BaseModel):
    restored: int


class OrganEvent(pydantic.BaseModel):
    id: int
    organ_id: int
    organ_name: str
    event_type: str
    occurred_at: str
    actor_user_id: int | None
    target_user_id: int | None
    owner_only: bool
    details: dict[str, typing.Any]
    actor: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    target: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    inviter: typing.Optional[typing.Union["AnswerUserBody", None]] = None


class OrganInfo(pydantic.BaseModel):
    id: int
    name: str
    owner: typing.Optional[typing.Union["AnswerMemberInfo", None]] = None
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
    member_counts: int = 0
    created_at: str


class OrganQuestWeek(pydantic.BaseModel):
    week_start: datetime.date
    week_end: datetime.date
    code: str
    name: str
    kind: typing.Literal['answers', 'team', 'activity']
    target: int
    participants: int
    reward: int


class OrganQuestResult(pydantic.BaseModel):
    organ_id: int
    organ_name: str
    points: int
    completions: int
    progress: int


class AnswerOrganQuest(OrganQuestResult):
    quest: OrganQuestWeek
    contributions: dict[int, int]
    warehouse_id: int | None
    reward_item: ItemInfo


class AnswerOrganQuestRanking(pydantic.BaseModel):
    quest: OrganQuestWeek
    results: list[OrganQuestResult]
    page: Page
    count: int


class OrganInvitation(pydantic.BaseModel):
    invitation_id: str
    organ_id: int
    organ_name: str
    inviter_user_id: int
    recipient_user_id: int
    expires_at: str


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


class ProfileAchievement(pydantic.BaseModel):
    code: str
    name: str
    emodzi: str
    custom_emodzi_id: typing.Optional[str | None] = None
    description: str
    rarity: "AchievementRarity"
    showcase_position: int


class PromoCodeInfo(pydantic.BaseModel):
    id: int
    code: str
    owner_id: int | None
    total_activation_limit: int | None
    user_activation_limit: int | None
    activation_cooldown_seconds: int
    total_activation_count: int
    items: list["PromoCodeItemInfo"]
    buffs: list["PromoCodeBuffInfo"] = pydantic.Field(default_factory=list)


class PromoCodeItemInfo(pydantic.BaseModel):
    sketch_id: int
    quantity: int
    data: dict[str, typing.Any]


class PromoCodeBuff(pydantic.BaseModel):
    definition: str
    magnitude: float | None = None
    duration_seconds: int | None = None
    uses: int | None = None


class PromoCodeBuffInfo(PromoCodeBuff):
    magnitude: float
    name: str
    bonus: str


class PromoCodeReward(pydantic.BaseModel):
    item_id: int
    quantity: int


class QueryChatSetting(pydantic.BaseModel):
    parametrs: dict[str, typing.Any]


class QueryChatSettingDefault(pydantic.BaseModel):
    to_default: "ChatSettingDefault"


class QueryChatUpdate(pydantic.BaseModel):
    telegram: "TelegramChatBody"
    owner_id: typing.Optional[int | None] = None

    @pydantic.model_serializer(mode="wrap")
    def serialize_update(self, handler):
        data = handler(self)
        if "owner_id" not in self.model_fields_set:
            data.pop("owner_id", None)
        return data


class QueryDiscordServerUpdate(pydantic.BaseModel):
    discord: "DiscordServerBody"


class QueryItemChange(pydantic.BaseModel):
    purpose_user_id: int
    item_id: int
    quantity: int = 1


class QueryItemTransfer(pydantic.BaseModel):
    purpose_user_id: int
    item_id: int
    quantity: int = 1


class QueryItemUse(pydantic.BaseModel):
    action: typing.Optional[str | None] = None
    purpose_user_id: typing.Optional[int | None] = None
    item_id: int
    stack_id: int
    quantity: int = 1
    arguments: typing.Optional[dict[str, typing.Any]] = None


class QueryLLMAsk(pydantic.BaseModel):
    prompt: str
    system: typing.Optional[str | None] = None
    model: typing.Optional[str | None] = None
    temperature: typing.Optional[float | None] = None
    max_tokens: typing.Optional[int | None] = None


class QueryLLMChat(pydantic.BaseModel):
    messages: list["LLMMessage"]
    model: typing.Optional[str | None] = None
    temperature: typing.Optional[float | None] = None
    max_tokens: typing.Optional[int | None] = None


class QueryNewsPaperSetting(pydantic.BaseModel):
    parametrs: dict[str, typing.Any]


class QueryNewsPaperSettingDefault(pydantic.BaseModel):
    to_default: "OrganSettingDefault"


class QueryOrganAnnouncement(pydantic.BaseModel):
    text: str


class QueryOrganSetting(pydantic.BaseModel):
    parametrs: dict[str, typing.Any]


class QueryOrganSettingDefault(pydantic.BaseModel):
    to_default: "OrganSettingDefault"


class QueryPromoCodeActivate(pydantic.BaseModel):
    code: str


class QueryPromoCodeCreate(pydantic.BaseModel):
    code: str
    items: list["PromoCodeReward"] = pydantic.Field(default_factory=list)
    buffs: list["PromoCodeBuff"] = pydantic.Field(default_factory=list)
    total_activation_limit: int = 1
    user_activation_limit: int | None = 1
    activation_cooldown_seconds: int = 0


class QueryPromoCodeExists(pydantic.BaseModel):
    code: str


class QueryPromoCodeSettings(pydantic.BaseModel):
    total_activation_limit: int | None = None
    user_activation_limit: int | None = None
    activation_cooldown_seconds: int | None = None


class QueryQuestionCreate(pydantic.BaseModel):
    purpose_user_id: typing.Optional[int | None] = None
    question: "QuestionCreate"


class QueryQuestionUpdate(pydantic.BaseModel):
    question: "QuestionUpdate"


class QueryUserSetting(pydantic.BaseModel):
    parametrs: dict[str, typing.Any]


class QueryUserSettingDefault(pydantic.BaseModel):
    to_default: "UserSettingDefault"


class QueryUserUpdate(pydantic.BaseModel):
    platform: str
    telegram: typing.Optional[typing.Union["TelegramBody", None]] = None
    discord: typing.Optional[typing.Union["DiscordBody", None]] = None


class QueryWarehouseSettingDefault(pydantic.BaseModel):
    to_default: "WarehouseSettingDefault"


class Question(pydantic.BaseModel):
    body: str
    description: typing.Optional[str | None] = None
    tags: typing.Optional[list[str]] = None
    question_id: int
    is_hidden: typing.Optional[bool] = None
    answers: list["QuestionAnswer"]
    rating: typing.Optional[typing.Union["RatingInfo", None]] = None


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
    tags: typing.Optional[list[str]] = None
    correct_answers: list[str]
    incorrect_answers: list[str]


class QuestionSummary(pydantic.BaseModel):
    body: str
    description: typing.Optional[str | None] = None
    tags: typing.Optional[list[str]] = None
    question_id: int
    is_hidden: typing.Optional[bool] = None
    total_answers: int
    rating: typing.Optional[typing.Union["RatingInfo", None]] = None


class QuestionUpdate(pydantic.BaseModel):
    question_id: int
    name: typing.Optional[str | None] = None
    description: typing.Optional[str | None] = None
    tags: typing.Optional[list[str] | None] = None
    is_hidden: typing.Optional[bool | None] = None
    answers: typing.Optional[list["QuestionAnswerUpdate"] | None] = None


class RatingInfo(pydantic.BaseModel):
    value: float
    deviation: float
    volatility: float


class ReaderInfo(pydantic.BaseModel):
    news_paper_name: str | None
    news_paper_id: int | None
    rank: int | None
    rank_name: str | None


class ResourceReward(pydantic.BaseModel):
    item_tag: str
    quantity: int
    item: typing.Optional[typing.Union["ItemInfo", None]] = None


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


class SettingGroupMetadata(pydantic.BaseModel):
    tag: str
    name: str
    emodzi: typing.Optional[str | None] = None
    custom_emodzi_id: typing.Optional[str | None] = None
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
    min_items: typing.Optional[int | None] = None
    max_items: typing.Optional[int | None] = None
    item_type: typing.Optional[str | None] = None
    unique_items: bool = False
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
    min_items: typing.Optional[int | None] = None
    max_items: typing.Optional[int | None] = None
    item_type: typing.Optional[str | None] = None
    unique_items: bool = False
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
    text_value: str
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


class SettingTypeMetadata(pydantic.BaseModel):
    name: str
    description: str
    emodzi: str
    custom_emodzi_id: typing.Optional[str | None] = None


class ShopAvailability(pydantic.BaseModel):
    blocked_by: list[str]
    remaining: dict[str, typing.Any]
    resets_at: dict[str, typing.Any]


class ShopBuy(pydantic.BaseModel):
    price: str
    quantity: int = 1


class ShopOffer(pydantic.BaseModel):
    code: str
    item: "ItemInfo"
    prices: dict[str, typing.Any]
    parameters: OfferParameters = pydantic.Field(default_factory=OfferParameters)
    availability: "ShopAvailability"


class ShopOfferPage(pydantic.BaseModel):
    offers: list["ShopOffer"]
    count: int
    page: int
    pages: int


class ShopPurchase(pydantic.BaseModel):
    code: str
    item: "ItemInfo"
    paid: list["ItemInfo"]


class TelegramBody(pydantic.BaseModel):
    tg_id: int
    username: typing.Optional[str | None] = None
    fullname: typing.Optional[str | None] = None


class TelegramChatBody(pydantic.BaseModel):
    tg_id: int
    username: typing.Optional[str | None] = None
    fullname: str
    type_: str = pydantic.Field(alias="type")

    model_config = pydantic.ConfigDict(populate_by_name=True, serialize_by_alias=True)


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
    name_source: str = 'telegram'
    get_notify: bool
    notify_activity_points: bool = True
    notify_limits: bool = True
    notify_achievement: bool = True
    notify_madness_warning: bool = True
    notify_madness_threshold: bool = True
    notify_madness_protection_end: bool = True
    notify_madness_loss: bool = True
    notify_item_give: bool = True
    notify_item_take: bool = True
    notify_item_transfer: bool = True
    notify_organ: bool = True
    block_account_link_codes: bool = False
    notify_platform: str
    notify_batch_interval: str = 'off'
    use_telegram_features: bool = True
    use_ephemeral_message: bool
    use_rich_message: bool = True
    use_discord_ephemeral_message: bool = True
    is_ephemeral: bool = False
    is_send_to_private: bool = False


class ValidationError(pydantic.BaseModel):
    loc: list[str | int]
    msg: str
    type_: str = pydantic.Field(alias="type")
    input: typing.Optional[typing.Any] = None
    ctx: typing.Optional[dict[str, typing.Any]] = None

    model_config = pydantic.ConfigDict(populate_by_name=True)


class WarehouseAccessOverride(pydantic.BaseModel):
    view: bool | None
    deposit: bool | None
    withdraw: bool | None


class WarehouseContents(pydantic.BaseModel):
    warehouse: "WarehouseInfo"
    items: list["ItemInfo"]
    page: "Page"
    count: int


class WarehouseInfo(pydantic.BaseModel):
    name: str
    id: int
    permissions: "WarehousePermissions"
    description: typing.Optional[str | None] = None


class WarehouseName(pydantic.BaseModel):
    name: str


class WarehousePermissions(pydantic.BaseModel):
    view: bool
    deposit: bool
    withdraw: bool
    manage: bool


class WarehouseSettingDefault(pydantic.BaseModel):
    parametr: str | None
    group: str | None
    is_all: bool = False


class WarehouseSettings(pydantic.BaseModel):
    warehouse_id: int
    settings: "OrganSettingValidate"


class WarehouseSettingsValues(pydantic.BaseModel):
    warehouse_id: int
    values: dict[str, typing.Any]


class WarehouseTransfer(pydantic.BaseModel):
    item_id: int
    quantity: int = 1
    source_warehouse_id: typing.Optional[int | None] = None
    target_warehouse_id: typing.Optional[int | None] = None


class WarehouseTransferResult(pydantic.BaseModel):
    item_id: int
    quantity: int = 1
    source_warehouse_id: typing.Optional[int | None] = None
    target_warehouse_id: typing.Optional[int | None] = None
    target_quantity: int


class AppValidateApiNewspaperAnswerredactrank(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    news_paper: "NewsPaperInfo"
    new_rank: int
    old_rank: int


class AppValidateApiOrganAnswerredactrank(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    new_rank: int
    old_rank: int


class SettingsMetadataSettingsGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingTypesSettingsTypesGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingGroupsSettingsGroupsGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingTypeMetadataSettingsTypeGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingNameSettingsNameGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingGroupMetadataSettingsGroupGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetInfoInfoGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserNewUserUpdatePutHeaders(pydantic.BaseModel):
    user_id: int | None = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserTelegramUserGetHeaders(pydantic.BaseModel):
    user_id: int | None = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSearchUserSearchGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserListUserListGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserDeleteUserDeletePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatUpdateChatUpdatePutHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class DiscordServerUpdateDiscordServerUpdatePutHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatTelegramChatGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatDeleteChatDeleteHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsChatSettingsPostHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsValuesChatSettingsValuesPostHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsRedactChatSettingsRedactPatchHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsDefaultChatSettingsDefaultPatchHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsUserSettingsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsValuesUserSettingsValuesPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsRedactUserSettingsRedactPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsDefaultUserSettingsDefaultPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkCreateAccountLinksPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkUnlinkAccountLinksDeleteHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkCurrentAccountLinksCurrentGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkCloseAccountLinksHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkStatusAccountLinksHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkConfirmDiscordAccountLinksHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkConfirmTelegramAccountLinksHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsActivityPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsVoiceActivityVoicePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsCountActivityPointsGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsLimitActivityLimitGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsLimitResetActivityLimitResetPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsLimitResetGlobalActivityLimitResetGlobalPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementMetricsRestoreAchievementsMetricsRestorePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseAchievementCatalogAchievementsCatalogGet(ListResponse[AchievementCatalogEntry]):
    pass

class AchievementCatalogAchievementsCatalogGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseAchievementCollectionAchievementsCollectionGet(ListResponse[AchievementProgress]):
    pass

class AchievementCollectionAchievementsCollectionGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementCollectionPagesAchievementsCollectionPagesGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementBalanceAchievementsBalanceGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementStatisticsAchievementsStatsGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementShowcaseAchievementsShowcasePutHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseAchievementInfoAchievementsCodeGet(ListResponse[AchievementProgress]):
    pass

class AchievementInfoAchievementsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderInfoBeyonderInfoGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderDrinkBeyonderDrinkPutHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderUpseqBeyonderUpseqPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderDowseqBeyonderDownseqPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderSistemInfoBeyonderSistemInfoGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderTimeInfoBeyonderTimeInfoGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderTimeReplaceBeyonderTimeReplacePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderTimeRedactBeyonderTimeRedactPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderKillBeyonderKillPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderStudyMethodActionBeyonderMethodActionStudyPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderListBeyonderListGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementHistoryBeyonderHistoryHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementCreateBeyonderHistoryHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementRestoreBeyonderHistoryRestorePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementRestoreAllBeyonderHistoryRestoreAllPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganChronicleOrganChronicleGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganChronicleRestoreOrganChronicleRestorePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganChronicleEventOrganChronicleHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganMemberOrganMemberPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSearchOrganSearchGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInfoOrganInfoPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInfoMembersOrganInfoMembersPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInfoDescriptionOrganInfoDescriptionPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganListOrganListGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTopMembersOrganTopMembersGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTopDaysOrganTopDaysGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganLoginOrganLoginPutHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganAnnouncementAccessOrganAnnouncementsAccessGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganAnnouncementSendOrganAnnouncementsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationListOrganInvitationsGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationCreateOrganInvitationsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationGetOrganInvitationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationRevokeOrganInvitationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationAcceptOrganInvitationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationDeclineOrganInvitationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationListOrganApplicationsGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationCreateOrganApplicationsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationGetOrganApplicationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationRevokeOrganApplicationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationAcceptOrganApplicationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationDeclineOrganApplicationsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseWarehouseListOrganWarehousesGet(ListResponse[WarehouseInfo]):
    pass

class WarehouseListOrganWarehousesGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseCreateOrganWarehousesPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseTransferOrganWarehousesTransferPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseContentsOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseRenameOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseDeleteOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsValuesOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsRedactOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsDefaultOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseAccessGetOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseAccessReplaceOrganWarehousesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganExitOrganExitPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganCreateOrganCreatePutHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseOrganDeleteOrganDeletePatch(pydantic.BaseModel):
    pass

class OrganDeleteOrganDeletePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsOrganSettingsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsValuesOrganSettingsValuesPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsRedactOrganSettingsRedactPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsDefaultOrganSettingsDefaultPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganCaptureOrganCapturePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganUprankOrganUprankPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganDownrankOrganDownrankPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganKickOrganKickPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTitulRedactOrganTitulRedactPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTitulDeleteOrganTitulDeletePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganGiveOrganGivePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionCreatePlayerQuestionCreatePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionUpdatePlayerQuestionUpdatePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseQuestionDeletePlayerQuestionDeletePatch(pydantic.BaseModel):
    pass

class QuestionDeletePlayerQuestionDeletePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionAnswerPlayerQuestionAnswerPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionAnswerIncorrectPlayerQuestionAnswerIncorrectPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionSearchPlayerQuestionSearchPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionListPlayerQuestionListPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionRandomPlayerQuestionRandomPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionMyPlayerQuestionMyPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionStatisticsPlayerQuestionStatisticsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionUserStatisticsPlayerQuestionStatisticsUserPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionLimitPlayerQuestionLimitGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemGiveItemGivePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    notify_recipient: bool = pydantic.Field(serialization_alias="notify_recipient")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemTakeItemTakePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    notify_recipient: bool = pydantic.Field(serialization_alias="notify_recipient")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemTransferItemTransferPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemUseItemUsePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemInventoryItemInventoryPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemListItemListGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemInfoItemHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemInventoryInfoItemInventoryItemPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseShopListShopListGet(ListResponse[ShopOffer]):
    pass

class ShopListShopListGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopPagesShopPagesGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopOfferShopHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopAvailabilityShopHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopBuyShopHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeExistsPromocodeExistsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeCreatePromocodeCreatePutHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeListPromocodeListPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeInfoPromocodeInfoPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeSettingsRedactPromocodeSettingsRedactPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeActivatePromocodeActivatePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSearchNewspaperSearchGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperAllNewspaperAllPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperListNewspaperListPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperListWhereEditorNewspaperEditorsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperForSubscribeNewspaperForSubscribePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperInfoNewspaperInfoPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperInfoDescriptionNewspaperInfoDescriptionPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperReadersNewspaperReadersPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperReaderNewspaperReaderPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperCreateNewspaperCreatePutHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseNewsPaperDeleteNewspaperDeletePatch(pydantic.BaseModel):
    pass

class NewsPaperDeleteNewspaperDeletePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSubscribeNewspaperSubscribePutHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperUnsubscribeNewspaperUnsubscribePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperNotifyNewspaperNotifyPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperMakeEditorNewspaperEditorMakePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperFireEditorNewspaperEditorFirePatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperCaptureNewspaperCapturePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperGiveNewspaperGivePostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsNewspaperSettingsPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsValuesNewspaperSettingsValuesPostHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsRedactNewspaperSettingsRedactPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsDefaultNewspaperSettingsDefaultPatchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SearchSeqWikiSeqSearchGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqsWikiSeqAllGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqWikiSeqGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SearchPathWikiPathSearchGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetPathsWikiPathAllGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetPathWikiPathGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqByPathIdWikiPathSeqGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqsByPathIdWikiPathSeqsGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SearchGaWikiGaSearchGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGasWikiGaAllGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGaWikiGaGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetPathByGaIdWikiGaPathsGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGroupsWikiGroupAllGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGroupWikiGroupGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class StatsAllStatsAllGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class StatsLeaderboardStatsLeaderboardsHeaders(pydantic.BaseModel):
    user_id: int | None = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LogsFileGetLogsFileGet200Response(pydantic.BaseModel):
    pass

class LogsFileGetLogsFileGet200Response(pydantic.BaseModel):
    data: dict[str, typing.Any]


class LogsFileGetLogsFileGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LogsFileNamesLogsFileNamesGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LlmAskLlmAskPostHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LlmChatLlmChatPostHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LlmChatJsonLlmChatJsonPostHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LlmChatStreamLlmChatStreamPost200Response(pydantic.BaseModel):
    data: dict[str, typing.Any]


class LlmChatStreamLlmChatStreamPostHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LlmModelsLlmModelsGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class MainEndpointHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")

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


class PromotionPreview(pydantic.BaseModel):
    old_seq: int
    new_seq: int
    points_before: int
    points_after: int
    growth_before: int
    growth_after: int
    calming_before: int
    calming_after: int
    threshold_before: int
    threshold_after: int
    stage_before: str | None
    stage_after: str | None
    path_changed: bool
