from aiogram.types import InlineKeyboardButton, DisabledButton

from app.tg.buttons.base import BotIKB
from app.tg.callback.back_values import BeyonderBackValues
from app.tg.callback.base import BackCall
from app.tg.callback.main import MainInfoByIdCall
from app.tg.callback.beyonder import (
    BeyonderBackCall,
    BeyonderInfoCall,
    BeyonderInfoByIdCall,
    BeyonderHistoryCall,
    BeyonderHistoryRestoreCall,
    BeyonderContextPageCall,
    BeyonderTimeInfoCall,
    BeyonderUpSeqCall,
    BeyonderStudyMethodActionCall,
    BeyonderMethodActionBackCall,
    BeyonderMeditationCall,
    DrinkCall,
    KillCall,
)
from app.tg.callback.wiki import PathCall
from app.validate.core import AnswerBeyonderInfo, AnswerPathInfo


class BeyonderIKB(BotIKB):
    def back(self, where: str):
        return self.builder.button(text='↩️ Назад', callback_data=BeyonderBackCall(where=where, tg_id=self.tg_id)).as_markup()

    def info_card(self, data: AnswerBeyonderInfo, where: str | None = None):
        purpose = data.purpose
        if purpose is None or purpose.telegram is None:
            return self.builder.as_markup()

        telegram = purpose.telegram
        is_owner = telegram.tg_id == self.tg_id

        def button(text, callback):
            return InlineKeyboardButton(text=text, callback_data=callback.pack())

        if is_owner:
            if data.beyonder is None:
                self.builder.row(button('🧪 Выпить зелье', DrinkCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id, seq=9)))
            elif data.beyonder.seq >= 0:
                self.builder.row(button('🚀 Продвинуться', BeyonderUpSeqCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id)))

        self.builder.row(
            button('⏱ Дата продвижения', BeyonderTimeInfoCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id)),
            button('📜 История', BeyonderHistoryCall(user_id=purpose.user_id, page=0, tg_id=self.tg_id)),
        )
        if is_owner:
            actions = []
            if data.madness is not None:
                actions.append(button('🧘 Медитация', BeyonderMeditationCall(action='start', tg_id=self.tg_id)))
            if data.points and data.points.study_method_action < 1:
                actions.append(button('📖 Изучить метод', BeyonderStudyMethodActionCall(tg_id=self.tg_id)))
            if actions:
                self.builder.row(*actions)
            self.builder.row(button('☠️ Потерять контроль', KillCall(purpose_tg_id=telegram.tg_id, tg_id=self.tg_id)))

        main_card = MainInfoByIdCall(user_id=purpose.user_id, tg_id=self.tg_id)
        if where == BeyonderBackValues.info:
            navigation = [button('↩️ Назад', main_card)]
        else:
            navigation = [button('🪪 Главная карточка', main_card)]
            if where == BeyonderBackValues.list:
                navigation.append(button('↩️ К списку', BeyonderBackCall(where=where, tg_id=self.tg_id)))
        self.builder.row(*navigation)
        return self.builder.as_markup()

    def meditation(self, *, token: str, confirm: bool = False, allow_max: bool = False):
        if confirm:
            self.builder.button(text='✅ Подтвердить', callback_data=BeyonderMeditationCall(action='confirm', tg_id=self.tg_id, token=token))
        elif allow_max:
            self.builder.button(text='🧘 Снять максимум', callback_data=BeyonderMeditationCall(action='max', tg_id=self.tg_id, token=token))
        self.builder.button(text='↩️ К карточке', callback_data=BeyonderMeditationCall(action='cancel', tg_id=self.tg_id, token=token))
        return self.builder.adjust(1).as_markup()

    def advancement_history(self, user_id: int, page: int, max_page: int, *, show_restore: bool = False):
        if page > 0:
            self.builder.button(
                text='⬅️',
                callback_data=BeyonderHistoryCall(user_id=user_id, page=page - 1, tg_id=self.tg_id),
            )
        if page + 1 < max_page:
            self.builder.button(
                text='➡️',
                callback_data=BeyonderHistoryCall(user_id=user_id, page=page + 1, tg_id=self.tg_id),
            )
        self.builder.adjust(2)
        if show_restore:
            self.builder.row(InlineKeyboardButton(
                text='📥 Импортировать историю',
                callback_data=BeyonderHistoryRestoreCall(tg_id=self.tg_id).pack(),
            ))
        self.builder.row(InlineKeyboardButton(
            text='↩️ К карточке потустороннего',
            callback_data=BeyonderInfoByIdCall(user_id=user_id, tg_id=self.tg_id).pack(),
        ))
        return self.builder.as_markup()

    def accert_kill(self, purpose_tg_id: int):
        self.builder.button(text='✅ Да', callback_data=KillCall(accert=True, purpose_tg_id=(purpose_tg_id or self.tg_id), tg_id=self.tg_id))
        self.builder.button(text='❌ Нет', callback_data=KillCall(cancel=True, purpose_tg_id=(purpose_tg_id or self.tg_id), tg_id=self.tg_id))
        return self.builder.adjust(2).as_markup()

    def confirm_upseq(self, paths: list[AnswerPathInfo], path_id: int, purpose_tg_id: int, seq: int | None = None):
        for path in sorted(paths, key=lambda item: item.path_id):
            self.builder.button(
                text=f'{"✅ " if path.path_id == path_id else ""}{path.name}',
                icon_custom_emoji_id=path.custom_emodzi_id,
                callback_data=BeyonderUpSeqCall(
                    purpose_tg_id=purpose_tg_id,
                    path_id=path.path_id,
                    seq=seq,
                    tg_id=self.tg_id,
                ),
            )
        self.builder.adjust(3, 2)
        self.builder.row(*[InlineKeyboardButton(
            text='✅ Продвинуться',
            callback_data=BeyonderUpSeqCall(
                purpose_tg_id=purpose_tg_id,
                path_id=path_id,
                seq=seq,
                confirmed=True,
                tg_id=self.tg_id,
            ).pack(),
        ),
        InlineKeyboardButton(
            text='❌ Отмена',
            callback_data=BeyonderUpSeqCall(
                purpose_tg_id=purpose_tg_id,
                confirmed=False,
                tg_id=self.tg_id,
            ).pack(),
        )], width=1)
        return self.builder.as_markup()

    def list(self, datas: list[AnswerBeyonderInfo], page: int, max_page: int, path_id: int, where: str | None = None, *, context_ref: str):
        for data in datas:
            telegram = data.purpose.telegram if data.purpose else None
            if telegram is None:
                continue
            name = data.purpose.name or telegram.fullname or telegram.username or 'Неизвестный'
            seq_text = data.beyonder.seq if data.beyonder and data.beyonder.seq is not None else '🏵'
            self.builder.button(text=f'{seq_text if seq_text >= 0 else '🏵'} - {name}', callback_data=BeyonderInfoByIdCall(user_id=data.purpose.user_id, tg_id=self.tg_id, origin='list'))
        self.builder.adjust(1)
        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(text='⏪', callback_data=BeyonderContextPageCall(page=page_back if page_back > 0 else 0, context_ref=context_ref, tg_id=self.tg_id).pack()))
                pages.append(InlineKeyboardButton(text='⬅️', callback_data=BeyonderContextPageCall(page=page-1, context_ref=context_ref, tg_id=self.tg_id).pack()))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(text='➡️', callback_data=BeyonderContextPageCall(page=page+1, context_ref=context_ref, tg_id=self.tg_id).pack()))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(text='⏩', callback_data=BeyonderContextPageCall(page=page_next if page_next < max_page - 1 else max_page - 1, context_ref=context_ref, tg_id=self.tg_id).pack()))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)
        if where:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=BackCall(where=where, tg_id=self.tg_id).pack()))
        else:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=PathCall(id=path_id, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def back_to_card(self, purpose_tg_id: int):
        return self.builder.button(text='↩️ Назад', callback_data=BeyonderInfoCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id)).as_markup()

    def method_action_study_back(self, purpose_tg_id: int):
        return self.builder.button(
            text='↩️ К карточке потустороннего',
            callback_data=BeyonderMethodActionBackCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id),
        ).as_markup()

    def time_info(self, purpose_tg_id: int, is_upseq: bool = False):
        if is_upseq and purpose_tg_id == self.tg_id:
            self.builder.button(text='🚀 Продвинуться', callback_data=BeyonderUpSeqCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        self.builder.button(text='↩️ Назад', callback_data=BeyonderInfoCall(purpose_tg_id=purpose_tg_id, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
