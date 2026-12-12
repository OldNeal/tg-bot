from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from app.tg.callback.setting_list import ListCall
from app.tg.callback.achievement import AchievementPageCall
from app.validate.achievement import AchievementOrigin
from app.validate.setting_list import ACHIEVEMENT_CALLBACK_TAG, list_maximum, revision, setting_tag_token


class SettingListIKB(BotIKB):
    def __init__(self, tg_id: int, callback_class: type[ListCall]):
        super().__init__(tg_id)
        self.callback_class = callback_class

    def list_editor(self, parameter, entity_id, *, showcase=False, prompt=False, labels=None):
        tag = ACHIEVEMENT_CALLBACK_TAG if showcase else setting_tag_token(parameter.tag)

        def call(action, index=0, rev=""):
            return self.callback_class(tg_id=self.tg_id, tag=tag, action=action,
                                      index=index, revision=rev, entity_id=entity_id).pack()
        rows = []
        if not prompt:
            rev = revision(parameter.value)
            labels = labels if labels is not None else parameter.choises or {}
            for index, value in enumerate(parameter.value):
                label = str(labels.get(str(value), value))
                row = [InlineKeyboardButton(text=f"🗑 {label}"[:60], callback_data=call("del", index, rev))]
                if index and showcase:
                    row.append(InlineKeyboardButton(text="⬆️", callback_data=call("up", index, rev)))
                if showcase and index + 1 < len(parameter.value):
                    row.append(InlineKeyboardButton(text="⬇️", callback_data=call("down", index, rev)))
                rows.append(row)
            maximum = list_maximum(parameter)
            if maximum is None or len(parameter.value) < maximum:
                rows.append([InlineKeyboardButton(text="➕ Добавить", callback_data=call("add"))])
        back = call("show" if prompt else "back")
        if showcase and entity_id in (1, 2) and not prompt:
            origin = AchievementOrigin.INFO if entity_id == 2 else AchievementOrigin.COMMAND
            back = AchievementPageCall(tg_id=self.tg_id, origin=origin).pack()
        rows.append([InlineKeyboardButton(text="↩️ Назад", callback_data=back)])
        return InlineKeyboardMarkup(inline_keyboard=rows)

    def achievement_picker(self, parameter, entity_id, options, page):
        page_size = 8
        page = min(max(page, 0), max(0, (len(options) - 1) // page_size))
        start = page * page_size
        rev = revision([parameter.value, [code for code, _ in options]])

        def button(text, action, index=0):
            callback = self.callback_class(
                tg_id=self.tg_id, tag=ACHIEVEMENT_CALLBACK_TAG, action=action,
                index=index, revision=rev if action == "pick" else "", entity_id=entity_id,
            )
            return InlineKeyboardButton(text=text[:60], callback_data=callback.pack())

        rows = [[button(name, "pick", index)] for index, (_, name) in
                enumerate(options[start:start + page_size], start)]
        navigation = []
        if page:
            navigation.append(button("◀️", "add", page - 1))
        if start + page_size < len(options):
            navigation.append(button("▶️", "add", page + 1))
        if navigation:
            rows.append(navigation)
        rows.append([button("↩️ Назад", "show")])
        return InlineKeyboardMarkup(inline_keyboard=rows)
