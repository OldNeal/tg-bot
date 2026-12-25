from app.tg.buttons.base import BotIKB
from app.tg.callback.buff_admin import BuffAdminCall


class BuffAdminIKB(BotIKB):
    def menu(self, ref, buttons):
        for label, action, value in buttons:
            self.builder.button(text=label, callback_data=BuffAdminCall(
                tg_id=self.tg_id, ref=ref, action=action, value=value))
        return self.builder.adjust(1).as_markup()
