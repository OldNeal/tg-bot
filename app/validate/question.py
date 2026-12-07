from pydantic import BaseModel


class QuestionRandomFilters(BaseModel):
    difficulty: int | None = None
    min_difficulty: int | None = None
    max_difficulty: int | None = None
    include: list[str] | None = None
    exclude: list[str] | None = None
