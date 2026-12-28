from typing import Literal

from pydantic import Field

from app.tg.callback.base import BackCall, BaseCall, PageCall, AccertCancelCall, ContextPageCall

class OrganCall(BaseCall, prefix='organ', full_name='organ'):
    pass

class OrganBackCall(BackCall, prefix='ob', full_name='organ_back'):
    pass

class OrganPageCall(PageCall, prefix='op', full_name='organ_page'):
    is_search: bool

class OrganInfoCall(OrganCall, prefix='oi', full_name='organ_info'):
    organ_id: int | None = None
    purpose_tg_id: int | None = None

class OrganInfoFromMemberCall(OrganCall, prefix='oifm', full_name='organ_info_from_member'):
    organ_id: int
    user_id: int
    from_info: bool = False

class OrganInfoFromListCall(OrganCall, prefix='oifl', full_name='organ_info_from_list'):
    organ_id: int
    page: int
    context_ref: str

class OrganCardContextCall(OrganCall, prefix='oicc', full_name='organ_card_context'):
    organ_id: int
    context_ref: str

class OrganCardMembersCall(OrganCardContextCall, prefix='oicm', full_name='organ_card_members'):
    pass

class OrganCardDescCall(OrganCardContextCall, prefix='oicd', full_name='organ_card_desc'):
    pass

class OrganMemberPageCall(PageCall, OrganInfoCall, prefix='omp', full_name='organ_member_page'):
    pass

class OrganInfoDescCall(OrganInfoCall, prefix='oid', full_name='organ_info_desc'):
    pass

class OrganInfoMembersCall(OrganInfoCall, prefix='oim', full_name='organ_info_members'):
    pass





class OrganSettingParametrCall(OrganCall, prefix='osp', full_name='organ_setting_parametr'):
    tag: str
    value: str | int | bool
    type: str

class OrganSettingGroupCall(OrganCall, prefix='osg', full_name='organ_setting_group'):
    tag: str

class OrganSettingGroupDefaultCall(OrganSettingGroupCall, prefix='ogd', full_name='organ_group_default'):
    pass

class OrganSettingModeCall(OrganCall, prefix='osm', full_name='organ_setting_mode'):
    is_json: bool = False

class OrganSettingParametrDefaultCall(OrganCall, prefix='ospd', full_name='organ_setting_parametr_default'):
    tag: str | None = None
    subtag: str | None = None
    is_all: bool = False

class OrganSettingParametrBooleanCall(OrganCall, prefix='ospb', full_name='organ_setting_parametr_boolean'):
    tag: str

class OrganSettingEditCall(OrganCall, prefix='ose', full_name='organ_setting_edit'):
    tag: str


class OrganQuestWarehouseCall(OrganCall, prefix='oqw', full_name='organ_quest_warehouse'):
    warehouse_id: int = 0
    page: int = 0
    select: bool = False

class OrganSettingRedactCall(OrganCall, prefix='osr', full_name='organ_setting_redact'):
    pass

class OrganSettingSubparameterCall(OrganCall, prefix='oss', full_name='organ_setting_subparameter'):
    tag: str
    subtag: str | None = None

class OrganSettingCall(OrganCall, prefix='os', full_name='organ_setting'):
    pass



class OrganMemberCall(OrganCall, prefix='om', full_name='organ_member'):
    purpose_tg_id: int

class OrganRankRedactCall(OrganMemberCall, prefix='orr', full_name='organ_rank_redact'):
    operation: str

class OrganTitulRedactCall(OrganMemberCall, prefix='otr', full_name='organ_titul_redact'):
    pass

class OrganTitulDeleteCall(OrganMemberCall, prefix='otd', full_name='organ_titul_delete'):
    pass

class OrganLoginCall(OrganInfoCall, prefix='ol', full_name='organ_login'):
    pass

class OrganCaptureCall(OrganCall, prefix='oc', full_name='organ_capture'):
    pass

class OrganDeleteCall(OrganCall, AccertCancelCall, prefix='od', full_name='organ_delete'):
    organ_id: int

class OrganSearchCall(OrganCall, prefix='os2', full_name='organ_search'):
    pass

class OrganCreateCall(OrganCall, prefix='oc2', full_name='organ_create'):
    pass

class OrganMyCall(OrganCall, prefix='om2', full_name='organ_my'):
    pass

class OrganExitCall(OrganCall, AccertCancelCall, prefix='oe', full_name='organ_exit'):
    pass

class OrganKickCall(OrganMemberCall, AccertCancelCall, prefix='ok', full_name='organ_kick'):
    pass

class OrganGiveCall(OrganMemberCall, AccertCancelCall, prefix='og', full_name='organ_give'):
    pass


class OrganMemberByIdCall(OrganCall, prefix='omi', full_name='organ_member_id'):
    user_id: int

class OrganMemberFromInfoCall(OrganCall, prefix='omfi', full_name='organ_member_from_info'):
    user_id: int

class OrganMemberFromMembersCall(OrganCall, prefix='omfl', full_name='organ_member_from_members'):
    user_id: int
    page: int
    context_ref: str


OrganFeatureAction = Literal[
    'chronicle', 'event_filter', 'announcements', 'announce', 'announce_send',
    'chron_restore', 'quest', 'quest_ranking', 'warehouses',
]


class OrganFeatureCall(BaseCall, prefix='of', full_name='organ_feature'):
    action: OrganFeatureAction
    object_id: int = Field(default=0, ge=0)
    page: int = Field(default=0, ge=0)
    event_filter: int = Field(default=0, ge=0)


class OrganChronicleEventCall(BaseCall, prefix='ocv', full_name='organ_chronicle_event'):
    # Hex keeps 64-bit event IDs within Telegram's callback size limit.
    event_ref: str = Field(pattern=r'^[0-9a-f]{1,16}$')
    organ_id: int = Field(gt=0)
    page: int = Field(ge=0)
    event_filter: int = Field(ge=0)

class OrganMembersContextPageCall(ContextPageCall, prefix='omcp', full_name='organ_members_context_page'):
    pass

class OrganListContextPageCall(ContextPageCall, prefix='olcp', full_name='organ_list_context_page'):
    pass
