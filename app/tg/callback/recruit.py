from app.tg.callback.base import BaseCall
from app.tg.deep.base import BaseDeep


class RecruitDeep(BaseDeep, prefix='recruit'):
    action: str
    ref: str


class RecruitCall(BaseCall, prefix="or", full_name="organ_recruit"):
    action: str
    scope: str = "i"
    ref: str = "0"
    page: int = 0
