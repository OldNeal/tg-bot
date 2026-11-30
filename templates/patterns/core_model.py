from app.core.schemas import AnswerBaseInfo


class FeatureBaseInfo(AnswerBaseInfo):
    @property
    def selected_user_id(self) -> int:
        return (self.purpose or self.user).user_id
