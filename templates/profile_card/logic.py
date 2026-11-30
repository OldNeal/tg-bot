from app.logic.base import BaseLogic
from app.logic.utils import class_decor
from templates.profile_card.models import ProfileCardData


@class_decor
class ProfileCardLogic(BaseLogic):
    async def own_card(self) -> ProfileCardData:
        info = await self.info(purpose_tg_id=self.tg_id)
        user = info.user
        name = user.name or self.fullname or str(user.user_id)
        return ProfileCardData(user_id=user.user_id, name=name)
