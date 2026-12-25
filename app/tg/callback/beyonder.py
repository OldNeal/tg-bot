from app.tg.callback.base import BackCall, BaseCall, AccertCancelCall, PageCall, ContextPageCall

class BeyonderCall(BaseCall, prefix='bey', full_name='beyonder'):
    pass

class BeyonderInfoCall(BaseCall, prefix='bi', full_name='beyonder_info'):
    purpose_tg_id: int
    path_id: int | None = None
    page: int | None = None
    where: str | None = None

class BeyonderBackCall(BackCall, prefix='bb', full_name='beyonder_back'):
    path_id: int | None = None
    page: int | None = None

class DrinkCall(BeyonderCall, prefix='drink', full_name='drink'):
    path_id: int | None = None
    path_name: str | None = None
    purpose_tg_id: int | None = None
    seq: int | None = None

class BeyonderTimeInfoCall(BaseCall, prefix='bti', full_name='beyonder_time_info'):
    purpose_tg_id: int

class BeyonderHistoryCall(PageCall, prefix='bh', full_name='beyonder_history'):
    user_id: int

class BeyonderHistoryRestoreCall(BaseCall, prefix='bhr', full_name='beyonder_history_restore'):
    pass

class BeyonderStudyMethodActionCall(BaseCall, prefix='bsma', full_name='beyonder_study_method_action'):
    pass

class BeyonderMethodActionBackCall(BaseCall, prefix='bmab', full_name='beyonder_method_action_back'):
    purpose_tg_id: int

class BeyonderUpSeqCall(BaseCall, prefix='bu', full_name='beyonder_upseq'):
    purpose_tg_id: int | None = None
    path_name: str | None = None
    path_id: int | None = None
    seq: int | None = None
    confirmed: bool | None = None

class BeyonderOtherPathCall(BaseCall, prefix='bop', full_name='beyonder_other_path'):
    purpose_tg_id: int
    seq: int | None = None

class KillCall(AccertCancelCall, prefix='kill', full_name='kill'):
    purpose_tg_id: int

class BeyonderListCall(AccertCancelCall, prefix='bl', full_name='beyonder_list'):
    path_id: int

class BeyonderListPageCall(PageCall, prefix='blp', full_name='beyonder_list_page'):
    path_id: int
    where: str | None = None
    return_value: str | None = None
    return_page: int | None = None

class BeyonderInfoByIdCall(BaseCall, prefix='bii', full_name='beyonder_info_id'):
    user_id: int
    origin: str | None = None


class BeyonderHistoryEditCall(BaseCall, prefix='bhed', full_name='beyonder_history_edit'):
    action: str

class BeyonderContextPageCall(ContextPageCall, prefix='blcp', full_name='beyonder_context_page'):
    pass

class BeyonderMeditationCall(BaseCall, prefix='bmed', full_name='beyonder_meditation'):
    action: str
    token: str = ''


class PromotionPathsCall(BaseCall, prefix='ppaths', full_name='promotion_paths'):
    group: int = 0
    page: int = 0
    search: bool = False


class PromotionBackCall(BaseCall, prefix='ppback', full_name='promotion_back'):
    pass
