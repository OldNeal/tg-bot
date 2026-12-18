from __future__ import annotations

import inspect
import typing
import decimal
import enum

import pydantic

from clientele.schemas import ListResponse  # noqa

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
    beyonders: int
    members: int
    organs: int
    paths: int
    gas: int
    news_papers: int
    questions: int
    activity_points_all_time: int


class AnswerBeyonderInfo(pydantic.BaseModel):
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


class AnswerQuestionSearch(pydantic.BaseModel):
    questions: list["QuestionSummary"]
    page: typing.Optional[typing.Union["Page", None]] = None
    count: int = 0
    search_value: str


class AnswerQuestionStatistics(pydantic.BaseModel):
    user: "AnswerUserBody"
    purpose: typing.Optional[typing.Union["AnswerUserBody", None]] = None
    chat: typing.Optional[typing.Union["AnswerChatBody", None]] = None
    question_id: int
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


class ChessBoardQuery(pydantic.BaseModel):
    game: typing.Union["ChessGameData", None]
    selected: str | None


class ChessBoardState(pydantic.BaseModel):
    game: "ChessGameData"
    squares: list[list[str | None]]
    white_turn: bool
    finished: bool
    is_check: bool = False
    is_checkmate: bool = False
    captured_by_white: list[str] = []
    captured_by_black: list[str] = []
    winner: typing.Optional[bool | None] = None
    selected: typing.Optional[str | None] = None
    movable_squares: list[str] = []
    legal_squares: list[str] = []
    attacked_squares: list[str] = []


class ChessChallengeQuery(pydantic.BaseModel):
    opponent_user_id: int | None


class ChessColorQuery(pydantic.BaseModel):
    color: str


class ChessGameData(pydantic.BaseModel):
    fen: str
    moves: typing.Optional[list[str]] = None


class ChessHistory(pydantic.BaseModel):
    games: list["ChessHistoryGame"]
    page: int
    per_page: int
    count: int


class ChessHistoryGame(pydantic.BaseModel):
    game_id: int
    started_at: str
    finished_at: str | None
    status: str
    result: str | None
    winner: bool | None
    game: "ChessGameData"
    current_fen: str
    half_moves: int
    captured_by_white: list[str]
    captured_by_black: list[str]
    owner_user_id: typing.Optional[int | None] = None
    opponent_user_id: typing.Optional[int | None] = None
    owner_is_white: bool = True


class ChessJoinQuery(pydantic.BaseModel):
    token: str


class ChessParticipant(pydantic.BaseModel):
    user_id: int
    name: str
    tg_id: typing.Optional[int | None] = None


class ChessPgn(pydantic.BaseModel):
    pgn: str


class ChessPlayerCard(pydantic.BaseModel):
    player: "ChessParticipant"
    statistics: "ChessStatistics"


class ChessSelectQuery(pydantic.BaseModel):
    game: "ChessGameData"
    selected: typing.Optional[str | None] = None
    square: str


class ChessSquareQuery(pydantic.BaseModel):
    square: str


class ChessStatistics(pydantic.BaseModel):
    games_started: int = 0
    games_finished: int = 0
    active: int = 0
    checkmates: int = 0
    draws: int = 0
    resignations: int = 0
    moves: int = 0


class ChessStoredBoard(pydantic.BaseModel):
    game: "ChessGameData"
    squares: list[list[str | None]]
    white_turn: bool
    finished: bool
    is_check: bool = False
    is_checkmate: bool = False
    captured_by_white: list[str] = []
    captured_by_black: list[str] = []
    winner: typing.Optional[bool | None] = None
    selected: typing.Optional[str | None] = None
    movable_squares: list[str] = []
    legal_squares: list[str] = []
    attacked_squares: list[str] = []
    game_id: int
    opponent_user_id: typing.Optional[int | None] = None
    status: str
    result: typing.Optional[str | None] = None
    owner: typing.Optional[typing.Union["ChessParticipant", None]] = None
    opponent: typing.Optional[typing.Union["ChessParticipant", None]] = None
    owner_is_white: bool = True
    owner_color: typing.Optional[str | None] = None
    opponent_color: typing.Optional[str | None] = None
    invite_token: typing.Optional[str | None] = None
    pgn: typing.Optional[str | None] = None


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
    quantity: typing.Optional[int | None] = None
    stacks: typing.Optional[list["InventoryStackInfo"] | None] = None


class JsonValue(pydantic.BaseModel):
    pass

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


class PlayerCard(pydantic.BaseModel):
    user_id: int
    player_id: typing.Optional[int | None] = None
    name: str
    tg_id: typing.Optional[int | None] = None
    games: "PlayerGames"


class PlayerGames(pydantic.BaseModel):
    chess: "ChessStatistics"
    erudite: typing.Optional[typing.Union["RatingInfo", None]] = None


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


class PromoCodeItemInfo(pydantic.BaseModel):
    sketch_id: int
    quantity: int
    data: dict[str, typing.Any]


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
    items: list["PromoCodeReward"]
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

    model_config = pydantic.ConfigDict(populate_by_name=True)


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
    notify_item_give: bool = True
    notify_item_take: bool = True
    notify_item_transfer: bool = True
    notify_organ: bool = True
    block_account_link_codes: bool = False
    notify_platform: str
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


class SettingsMetadataHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingTypesHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingGroupsHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingTypeMetadataHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingNameHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SettingGroupMetadataHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserNewHeaders(pydantic.BaseModel):
    user_id: int | None = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserTelegramHeaders(pydantic.BaseModel):
    user_id: int | None = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSearchHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserListHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserDeleteHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatUpdateHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class DiscordServerUpdateHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatTelegramHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatDeleteHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsValuesHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsRedactHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChatSettingsDefaultHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsValuesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsRedactHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class UserSettingsDefaultHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkUnlinkHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkCurrentHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkCloseHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkStatusHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkConfirmDiscordHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AccountLinkConfirmTelegramHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    platform: str = pydantic.Field(serialization_alias="platform")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsVoiceHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsCountHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsLimitHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsLimitResetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ActivityPointsLimitResetGlobalHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementMetricsRestoreHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseAchievementCatalogAchievementsCatalogGet(ListResponse[AchievementCatalogEntry]):
    pass

class AchievementCatalogHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseAchievementCollectionAchievementsCollectionGet(ListResponse[AchievementProgress]):
    pass

class AchievementCollectionHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementCollectionPagesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementBalanceHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementStatisticsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AchievementShowcaseHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseAchievementInfoAchievementsCodeGet(ListResponse[AchievementProgress]):
    pass

class AchievementInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderDrinkHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderUpseqHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderDowseqHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderSistemInfoHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderTimeInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderTimeReplaceHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderTimeRedactHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderKillHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderStudyMethodActionHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class BeyonderListHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementHistoryHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementRestoreHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class AdvancementRestoreAllHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganChronicleHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganChronicleRestoreHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganChronicleEventHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganMemberHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSearchHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInfoMembersHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInfoDescriptionHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganListHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTopMembersHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTopDaysHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganLoginHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganAnnouncementAccessHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganAnnouncementSendHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationListHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationRevokeHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationAcceptHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganInvitationDeclineHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationListHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationRevokeHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationAcceptHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganApplicationDeclineHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseWarehouseListOrganWarehousesGet(ListResponse[WarehouseInfo]):
    pass

class WarehouseListHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseTransferHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseContentsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseRenameHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseDeleteHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsValuesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsRedactHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseSettingsDefaultHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseAccessGetHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class WarehouseAccessReplaceHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganExitHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseOrganDeleteOrganDeletePatch(pydantic.BaseModel):
    pass

class OrganDeleteHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsValuesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsRedactHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganSettingsDefaultHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganCaptureHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganUprankHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganDownrankHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganKickHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTitulRedactHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganTitulDeleteHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class OrganGiveHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionUpdateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseQuestionDeletePlayerQuestionDeletePatch(pydantic.BaseModel):
    pass

class QuestionDeleteHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionAnswerHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionAnswerIncorrectHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionSearchHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionListHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionRandomHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionMyHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionStatisticsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionUserStatisticsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class QuestionLimitHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PlayerCardHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemGiveHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    notify_recipient: bool = pydantic.Field(serialization_alias="notify_recipient")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemTakeHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    is_admin: bool = pydantic.Field(serialization_alias="is_admin")
    notify_recipient: bool = pydantic.Field(serialization_alias="notify_recipient")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemTransferHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemUseHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemInventoryHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemListHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemInfoHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ItemInventoryInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseShopListShopListGet(ListResponse[ShopOffer]):
    pass

class ShopListHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopPagesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopOfferHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopAvailabilityHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ShopBuyHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeExistsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeListHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeSettingsRedactHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class PromocodeActivateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSearchHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperAllHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperListHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperListWhereEditorHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperForSubscribeHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperInfoHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperInfoDescriptionHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperReadersHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperReaderHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ResponseNewsPaperDeleteNewspaperDeletePatch(pydantic.BaseModel):
    pass

class NewsPaperDeleteHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSubscribeHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperUnsubscribeHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperNotifyHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperMakeEditorHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperFireEditorHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperCaptureHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperGiveHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsValuesHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsRedactHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class NewsPaperSettingsDefaultHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SearchSeqHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqsHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SearchPathHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetPathsHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetPathHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqByPathIdHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetSeqsByPathIdHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class SearchGaHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGasHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGaHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetPathByGaIdHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGroupsHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class GetGroupHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class StatsAllHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class StatsLeaderboardHeaders(pydantic.BaseModel):
    user_id: int | None = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LogsFileGet200Response(pydantic.BaseModel):
    pass

class LogsFileGet200Response(pydantic.BaseModel):
    data: dict[str, typing.Any]


class LogsFileGetHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class LogsFileNamesHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessBoardHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessSelectHeaders(pydantic.BaseModel):
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGameHistoryHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGameStartHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessChallengeCreateHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessStatisticsHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessPlayerCardHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGameBoardHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGamePgnHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGameSelectHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGameJoinHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGameColorHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
    chat_settings: str | None = pydantic.Field(serialization_alias="chat_settings")
    chat_id: int | None = pydantic.Field(serialization_alias="chat_id")

class ChessGameActionHeaders(pydantic.BaseModel):
    user_id: int = pydantic.Field(serialization_alias="user_id")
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