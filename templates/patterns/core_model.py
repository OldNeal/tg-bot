from app.core.schemas import AnswerProfileInfo


class FeatureBaseInfo(AnswerProfileInfo):
    @property
    def selected_user_id(self) -> int:
        return (self.purpose or self.user).user_id
