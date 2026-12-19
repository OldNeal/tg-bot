from app.tg.text.base import BaseText

class Emodzi(BaseText):
    TELEGRAM_ICON_ID = 5346289081477248303
    DISCORD_ICON_ID = 5343879548989617034

    @classmethod
    def telegram_icon(cls):
        return cls.html('📨').custom_emoji(cls.TELEGRAM_ICON_ID)

    @classmethod
    def discord_icon(cls):
        return cls.html('🎮').custom_emoji(cls.DISCORD_ICON_ID)

    @classmethod
    def activity_point_emodzi(self):
        return '💮'
