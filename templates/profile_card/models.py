from pydantic import Field

from app.validate.base import BaseValidate


class ProfileCardData(BaseValidate):
    user_id: int = Field(gt=0)
    name: str
