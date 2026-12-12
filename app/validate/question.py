from pydantic import BaseModel


class QuestionRandomFilters(BaseModel):
    include: list[str] | None = None
    exclude: list[str] | None = None
