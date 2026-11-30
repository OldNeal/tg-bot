from app.tg.text.base import BaseText
from templates.profile_card.models import ProfileCardData


class ProfileCardText(BaseText):
    @classmethod
    def card(cls, data: ProfileCardData, caption: str | None = None) -> str:
        lines = [cls.html('Профиль').bold(), cls.html(data.name).escape()]
        if caption:
            lines.append(cls.html(caption).escape())
        return cls.html.separator().join(lines)

    @staticmethod
    def caption_prompt() -> str:
        return 'Отправьте подпись одним сообщением.'
