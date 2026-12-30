from pydantic import BaseModel


class ProfileAchievement(BaseModel):
    name: str


class InfoCardBody(BaseModel):
    name: str
    internal_id: int
    username: str | None = None
    telegram_id: int | None = None
    organization: str | None = None
    rank: int | None = None
    rank_name: str | None = None
    title: str | None = None
    path: str | None = None
    seq_number: int | None = None
    seq_name: str | None = None
    great_old_one: str | None = None
    achievements: list[ProfileAchievement] | None = None
