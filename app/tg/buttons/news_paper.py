from aiogram.types import InlineKeyboardButton, DisabledButton

from app.validate.core import AnswerNewsPaperInfoReaders, AnswerReaderInfo, NewsPaperInfo, ForButtons
from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.callback.news_paper import (
    NewsPaperInfoCall,
    NewsPaperInfoDescCall,
    NewsPaperActionCall,
    NewsPaperCreateCall,
    NewsPaperFireEditorCall,
    NewsPaperGiveCall,
    NewsPaperMakeEditorCall,
    NewsPaperCaptureCall,
    NewsPaperMenuCall,
    NewsPaperNotifyCall,
    NewsPaperPageCall,
    NewsPaperContextPageCall,
    NewsPaperSearchCall,
    NewsPaperSubscribeCall,
    NewsPaperSettingsCall,
    NewsPaperSettingsDefaultCall,
    NewsPaperSettingsRedactCall,
    NewsPaperSettingsModeCall,
    NewsPaperSettingsGroupCall,
    NewsPaperSettingsGroupDefaultCall,
    NewsPaperSettingEditCall,
    NewsPaperUnsubscribeCall,
    NewsPaperDeleteCall,
    ReaderCall,
)
from app.tg.settings import is_setting_available, selected_setting_group, values_by_tag


class NewsPaperIKB(BotIKB):
    def news_papers(
        self,
        news_papers: list[NewsPaperInfo],
        page: int,
        max_page: int,
        mode: str = 'search',
        back_to_menu: bool = False,
        *, context_ref: str | None = None,
    ):
        for news_paper in news_papers:
            label = f'{news_paper.emodzi or "📰"} {news_paper.name}'
            callback_data = (
                NewsPaperActionCall(
                    action=mode,
                    news_paper_id=news_paper.id,
                    tg_id=self.tg_id,
                )
                if mode in {'subscribe', 'unsubscribe', 'notify', 'make_editor', 'fire_editor'}
                else NewsPaperInfoCall(news_paper_id=news_paper.id, tg_id=self.tg_id)
            )
            self.builder.button(text=label[:64], icon_custom_emoji_id=news_paper.custom_emodzi_id, callback_data=callback_data)
        self.builder.adjust(1)

        def page_call(target: int):
            if context_ref is not None:
                return NewsPaperContextPageCall(page=target, context_ref=context_ref, tg_id=self.tg_id).pack()
            return NewsPaperPageCall(page=target, mode=mode, tg_id=self.tg_id).pack()

        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(text='⏪', callback_data=page_call(page_back if page_back > 0 else 0)))
                pages.append(InlineKeyboardButton(text='⬅️', callback_data=page_call(page - 1)))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(text='➡️', callback_data=page_call(page + 1)))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(text='⏩', callback_data=page_call(page_next if page_next < max_page - 1 else max_page - 1)))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)

        if mode == 'search':
            self.builder.row(InlineKeyboardButton(text='✒️ Ввести запрос еще раз', callback_data=NewsPaperSearchCall(tg_id=self.tg_id).pack()))
        elif mode == 'editors':
            self.builder.row(InlineKeyboardButton(text='➕ Создать газету', callback_data=NewsPaperCreateCall(tg_id=self.tg_id).pack()))
        if back_to_menu:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад в меню', callback_data=NewsPaperMenuCall(tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def news_paper_info(
        self,
        news_paper_id: int,
        for_buttons: ForButtons,
        mode: str = 'search',
        page: int = 0,
    ):
        self.builder.button(text='🪶 Описание', callback_data=NewsPaperInfoDescCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        self.builder.button(text='🗞 Читатели', callback_data=NewsPaperPageCall(news_paper_id=news_paper_id, page=0, mode='readers', tg_id=self.tg_id))
        if for_buttons.is_redact_setting:
            self.builder.button(text='⚙️ Настройки', callback_data=NewsPaperSettingsCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        if for_buttons.is_delete:
            self.builder.button(text='🗑️ Удалить газету', callback_data=NewsPaperDeleteCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        if for_buttons.is_news:
            self.builder.button(text='📣 Выпустить новость', callback_data=NewsPaperNotifyCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        if for_buttons.is_capture:
            self.builder.button(text='👑 Захватить газету', callback_data=NewsPaperCaptureCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        if for_buttons.is_reader:
            self.builder.button(text='🔕 Отписаться', callback_data=NewsPaperUnsubscribeCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        else:
            self.builder.button(text='🔔 Подписаться', callback_data=NewsPaperSubscribeCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        self.builder.button(text='↩️ Назад', callback_data=NewsPaperPageCall(page=page, mode=mode, tg_id=self.tg_id))
        return self.builder.adjust(2, 1).as_markup()

    def readers(self, readers: list[AnswerReaderInfo], news_paper_id: int, page: int, max_page: int, *, context_ref: str):
        for reader in readers:
            telegram = reader.purpose.telegram
            if telegram is None:
                continue
            name = reader.purpose.name or telegram.fullname or telegram.username or 'Неизвестный'
            self.builder.button(text=f'{name} ({reader.reader.rank_name})', callback_data=ReaderCall(purpose_tg_id=telegram.tg_id, news_paper_id=news_paper_id, tg_id=self.tg_id))
        self.builder.adjust(1)
        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(
                        text='⏪',
                        callback_data=NewsPaperContextPageCall(
                            page=page_back if page_back > 0 else 0,
                            context_ref=context_ref,
                            tg_id=self.tg_id,
                        ).pack(),
                    ))
                pages.append(InlineKeyboardButton(
                    text='⬅️',
                    callback_data=NewsPaperContextPageCall(
                        page=page - 1,
                        context_ref=context_ref,
                        tg_id=self.tg_id,
                    ).pack(),
                ))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(
                    text='➡️',
                    callback_data=NewsPaperContextPageCall(
                        page=page + 1,
                        context_ref=context_ref,
                        tg_id=self.tg_id,
                    ).pack(),
                ))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(
                        text='⏩',
                        callback_data=NewsPaperContextPageCall(
                            page=page_next if page_next < max_page - 1 else max_page - 1,
                            context_ref=context_ref,
                            tg_id=self.tg_id,
                        ).pack(),
                    ))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)
        self.builder.row(InlineKeyboardButton(
            text='↩️ К газете',
            callback_data=NewsPaperInfoCall(
                news_paper_id=news_paper_id,
                tg_id=self.tg_id,
            ).pack(),
        ))
        return self.builder.as_markup()

    def create(self, news_paper_id: int):
        return self.builder.button(
            text='📰 Открыть карточку',
            callback_data=NewsPaperInfoCall(
                news_paper_id=news_paper_id,
                tg_id=self.tg_id,
            ),
        ).as_markup()

    def settings_values(self, news_paper_id: int, groups, group_tag: str | None = None):
        values = values_by_tag(groups)
        selected = selected_setting_group(groups, group_tag)
        for group in [selected] if selected else []:
            for parameter in group.parametrs:
                if parameter.is_hidden or not parameter.is_redact or not is_setting_available(parameter, values):
                    continue
                emoji = parameter.emodzi or group.emodzi or '⚙️'
                self.builder.button(
                    text=f'{emoji} {parameter.name}'[:60],
                    icon_custom_emoji_id=parameter.custom_emodzi_id or group.custom_emodzi_id,
                    callback_data=NewsPaperSettingEditCall(
                        news_paper_id=news_paper_id,
                        tag=parameter.tag,
                        tg_id=self.tg_id,
                    ),
                )
        self.builder.adjust(2)
        self.setting_groups(
            groups, selected.tag if selected else None,
            lambda tag: NewsPaperSettingsGroupCall(news_paper_id=news_paper_id, tag=tag, tg_id=self.tg_id),
            reset_callback=NewsPaperSettingsGroupDefaultCall(news_paper_id=news_paper_id, tag=selected.tag, tg_id=self.tg_id) if selected else None,
        )
        self.builder.row(InlineKeyboardButton(text='🔩 Сбросить', callback_data=NewsPaperSettingsDefaultCall(news_paper_id=news_paper_id, is_all=True, tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='🧾 Редактировать через JSON', callback_data=NewsPaperSettingsModeCall(news_paper_id=news_paper_id, is_json=True, tg_id=self.tg_id).pack()))
        self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=NewsPaperInfoCall(news_paper_id=news_paper_id, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def settings_json(self, news_paper_id: int):
        self.builder.button(text='⚙️ Редактировать кнопками', callback_data=NewsPaperSettingsModeCall(news_paper_id=news_paper_id, is_json=False, tg_id=self.tg_id))
        self.builder.button(text='✏️ Изменить через JSON', callback_data=NewsPaperSettingsRedactCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        self.builder.button(text='🔩 Сбросить', callback_data=NewsPaperSettingsDefaultCall(news_paper_id=news_paper_id, is_all=True, tg_id=self.tg_id))
        self.builder.button(text='↩️ Назад', callback_data=NewsPaperInfoCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def back_to_settings(self, news_paper_id: int):
        self.builder.button(text='↩️ К настройкам', callback_data=NewsPaperSettingsModeCall(news_paper_id=news_paper_id, is_json=False, tg_id=self.tg_id))
        return self.builder.as_markup()

    def settings_text_prompt(self, news_paper_id: int, tag: str | None = None, is_resettable: bool = False):
        if tag:
            self.builder.button(
                text='🔩 Сбросить параметр',
                callback_data=NewsPaperSettingsDefaultCall(news_paper_id=news_paper_id, tag=tag, tg_id=self.tg_id),
            )
        self.builder.button(text='↩️ К настройкам', callback_data=NewsPaperSettingsModeCall(news_paper_id=news_paper_id, is_json=False, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def reader(
        self,
        news_paper_id: int,
        page: int,
        purpose_tg_id: int,
        for_buttons: ForButtons,
    ):  
        if purpose_tg_id != self.tg_id:
            if for_buttons.is_redact_rank:
                self.builder.button(
                    text='➖ Снять с поста редактора',
                    callback_data=NewsPaperFireEditorCall(
                        purpose_tg_id=purpose_tg_id,
                        news_paper_id=news_paper_id,
                        tg_id=self.tg_id,
                    ),
                )
                self.builder.button(
                    text='➕ Сделать редактором',
                    callback_data=NewsPaperMakeEditorCall(
                        purpose_tg_id=purpose_tg_id,
                        news_paper_id=news_paper_id,
                        tg_id=self.tg_id,
                    ),
                )
            if for_buttons.is_give:
                self.builder.button(
                    text='👑 Передать газету',
                    callback_data=NewsPaperGiveCall(
                        purpose_tg_id=purpose_tg_id,
                        news_paper_id=news_paper_id,
                        tg_id=self.tg_id,
                    ),
                )
        self.builder.button(text='↩️ Назад', callback_data=NewsPaperPageCall(news_paper_id=news_paper_id, page=page, mode='readers', tg_id=self.tg_id))
        return self.builder.adjust(2, 1, 1).as_markup()

    def give_news_paper(self, news_paper_id: int, purpose_tg_id: int):
        self.builder.button(
            text='✅ Да',
            callback_data=NewsPaperGiveCall(
                accert=True,
                purpose_tg_id=purpose_tg_id,
                news_paper_id=news_paper_id,
                tg_id=self.tg_id,
            ),
        )
        self.builder.button(
            text='❌ Нет',
            callback_data=NewsPaperGiveCall(
                cancel=True,
                purpose_tg_id=purpose_tg_id,
                news_paper_id=news_paper_id,
                tg_id=self.tg_id,
            ),
        )
        return self.builder.adjust(2).as_markup()

    def confirm_unsubscribe(self, news_paper_id: int):
        self.builder.button(
            text='✅ Да',
            callback_data=NewsPaperUnsubscribeCall(
                accert=True,
                news_paper_id=news_paper_id,
                tg_id=self.tg_id,
            ),
        )
        self.builder.button(
            text='❌ Нет',
            callback_data=NewsPaperUnsubscribeCall(
                cancel=True,
                news_paper_id=news_paper_id,
                tg_id=self.tg_id,
            ),
        )
        return self.builder.adjust(2).as_markup()

    def confirm_delete(self, news_paper_id: int):
        self.builder.button(text='✅ Да, удалить', callback_data=NewsPaperDeleteCall(accert=True, news_paper_id=news_paper_id, tg_id=self.tg_id))
        self.builder.button(text='❌ Нет, отмена', callback_data=NewsPaperDeleteCall(cancel=True, news_paper_id=news_paper_id, tg_id=self.tg_id))
        return self.builder.adjust(2).as_markup()

    def back_to_menu(self):
        self.builder.button(text='↩️ Назад в меню', callback_data=NewsPaperMenuCall(tg_id=self.tg_id))
        return self.builder.as_markup()

    def back_to_info(self, news_paper_id: int):
        self.builder.button(text='↩️ Назад', callback_data=NewsPaperInfoCall(news_paper_id=news_paper_id, tg_id=self.tg_id))
        return self.builder.as_markup()

    def back_to_reader(self, news_paper_id: int, purpose_tg_id: int):
        self.builder.button(text='↩️ Назад', callback_data=ReaderCall(purpose_tg_id=purpose_tg_id, news_paper_id=news_paper_id, tg_id=self.tg_id))
        return self.builder.as_markup()
    
    def menu(self):
        self.builder.button(text='📝 Меню редактора', callback_data=NewsPaperPageCall(page=0, mode='editors', tg_id=self.tg_id))
        self.builder.button(text='🗞 Меню читателя', callback_data=NewsPaperPageCall(page=0, mode='list', tg_id=self.tg_id))
        self.builder.button(text='🔎 Найти газету', callback_data=NewsPaperSearchCall(tg_id=self.tg_id))
        self.builder.button(text='📜 Все газеты', callback_data=NewsPaperPageCall(page=0, mode='all', tg_id=self.tg_id))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
