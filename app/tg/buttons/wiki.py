from aiogram.types import CopyTextButton, InlineKeyboardButton, InlineKeyboardMarkup, DisabledButton

from app.tg.buttons.base import BotIKB, MenuCall, CancelCall
from app.tg.callback.wiki import WikiBackCall, PathCall, GroupCall, GACall, WikiSearchCall, WikiMenuCall, PathsSearchPageCall, GasSearchPageCall
from app.tg.callback.beyonder import DrinkCall, BeyonderListCall, BeyonderUpSeqCall
from app.tg.callback.back_values import WikiBackValues
from app.validate.core import AnswerAllPathInfo, AnswerPathInfo, AnswerGAInfo

class WikiIKB(BotIKB):    
    def back(self, where: str):
        return self.builder.button(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id)).as_markup()

    def groups_buttons(self, type: str, iter: list[str], group: str | None = None):
        self.builder.row(
            *[InlineKeyboardButton(text=('✅ ' if group == g else '') + g.title(), callback_data=GroupCall(name=g, type=type, tg_id=self.tg_id).pack()) for g in iter],
            width=len(iter))

    def paths_buttons(self, paths: list[AnswerPathInfo], values_in_string: int = 2, callback=None):
        for path in sorted(paths, key=lambda x: x.path_id):
            self.builder.button(text=path.name, icon_custom_emoji_id=path.custom_emodzi_id, callback_data=callback(path) if callback else PathCall(id=path.path_id, tg_id=self.tg_id))
        self.builder.adjust(values_in_string)

    def all_paths(self, paths: list[AnswerPathInfo], group: str, where: str | None = None):
        groups = self.sorted_groups(set([p.group for p in paths]))
        view_paths = [p for p in paths if p.group == group]
        self.paths_buttons(view_paths)
        self.groups_buttons('path', groups, group)
        if where:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()
    
    def paths(self, paths: list[AnswerPathInfo], max_page: int, page: int, search_ref: str, where: str | None = None):
        self.paths_buttons(paths, 1)
        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(text='⏪', callback_data=PathsSearchPageCall(page=page_back if page_back > 0 else 0, search_ref=search_ref, tg_id=self.tg_id).pack()))
                pages.append(InlineKeyboardButton(text='⬅️', callback_data=PathsSearchPageCall(page=page-1, search_ref=search_ref, tg_id=self.tg_id).pack()))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(text='➡️', callback_data=PathsSearchPageCall(page=page+1, search_ref=search_ref, tg_id=self.tg_id).pack()))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(text='⏩', callback_data=PathsSearchPageCall(page=page_next if page_next < max_page - 1 else max_page - 1, search_ref=search_ref, tg_id=self.tg_id).pack()))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)
        if where:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def path(self, path_id: int, where: str | None = None, buttons=None):
        if buttons is not None and not buttons.is_beyonder:
            self.builder.button(text='🧪 Выпить зелье', callback_data=DrinkCall(path_id=path_id, tg_id=self.tg_id))
        elif buttons is not None and buttons.can_upseq:
            self.builder.button(text='🚀 Продвинуться', callback_data=BeyonderUpSeqCall(
                path_id=path_id, purpose_tg_id=self.tg_id, tg_id=self.tg_id,
            ))
        self.builder.button(text='📊 Статистика', callback_data=BeyonderListCall(path_id=path_id, tg_id=self.tg_id))
        if where:
            self.builder.button(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()

    def gas_buttons(self, gas: list[AnswerGAInfo], values_in_string: int = 2):
        for ga in sorted(gas, key=lambda x: x.ga_id):
            self.builder.button(text=ga.name, icon_custom_emoji_id=ga.custom_emodzi_id, callback_data=GACall(id=ga.ga_id, tg_id=self.tg_id))
        self.builder.adjust(values_in_string)

    def all_gas(self, gas: list[AnswerGAInfo], group: str, where: str | None = None):
        groups = self.sorted_groups(set([g.group for g in gas]))
        view_gas = [g for g in gas if g.group == group]
        self.gas_buttons(view_gas)
        self.groups_buttons('ga', groups, group)
        if where:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()
    
    def gas(self, gas: list[AnswerGAInfo], max_page: int, page: int, search_ref: str, where: str | None = None):
        self.gas_buttons(gas, 1)
        pages = []
        if max_page > 1:
            if page > 0:
                if max_page >= 3:
                    page_back = page - 10
                    pages.append(InlineKeyboardButton(text='⏪', callback_data=GasSearchPageCall(page=page_back if page_back > 0 else 0, search_ref=search_ref, tg_id=self.tg_id).pack()))
                pages.append(InlineKeyboardButton(text='⬅️', callback_data=GasSearchPageCall(page=page-1, search_ref=search_ref, tg_id=self.tg_id).pack()))
            else:
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏪', disabled=DisabledButton()))
                pages.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))
            if page < max_page - 1:
                pages.append(InlineKeyboardButton(text='➡️', callback_data=GasSearchPageCall(page=page+1, search_ref=search_ref, tg_id=self.tg_id).pack()))
                if max_page >= 3:
                    page_next = page + 10
                    pages.append(InlineKeyboardButton(text='⏩', callback_data=GasSearchPageCall(page=page_next if page_next < max_page - 1 else max_page - 1, search_ref=search_ref, tg_id=self.tg_id).pack()))
            else:
                pages.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))
                if max_page >= 3:
                    pages.append(InlineKeyboardButton(text='⏩', disabled=DisabledButton()))
            self.builder.row(*pages)
        if where:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def ga(self, paths: list[AnswerPathInfo], where: str | None = None):
        self.paths_buttons(paths, 1)
        if where:
            self.builder.row(InlineKeyboardButton(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()
        
    def sorted_groups(self, groups: list[str]):
        return [g for g in groups if g.lower().startswith('зем')] + [g for g in groups if g.lower().startswith('вне')] + [g for g in groups if g.lower().startswith('пар')]

    def enter_search(self, is_back: bool):
        if is_back:
            self.builder.button(text='↩️ Назад', callback_data=WikiBackCall(where=WikiBackValues.menu, tg_id=self.tg_id))
        else:
            self.builder.button(text='↩️ Назад', callback_data=CancelCall(tg_id=self.tg_id))
        return self.builder.as_markup()

    def search(self, type: str, where: str | None = None):
        self.builder.button(text='🔍 Поискать еще раз', callback_data=WikiSearchCall(type=type, tg_id=self.tg_id))
        if where:
            self.builder.button(text='↩️ Назад', callback_data=WikiBackCall(where=where, tg_id=self.tg_id))
        else:
            self.builder.button(text='↩️ Назад', callback_data=CancelCall(tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
    
    def menu(self, wiki_type: str):
        if wiki_type == 'path':
            self.builder.button(text='📜 Список Путей', callback_data=WikiBackCall(where=WikiBackValues.paths, is_all=True, tg_id=self.tg_id))
        else:
            self.builder.button(text='📜 Список ВД', callback_data=WikiBackCall(where=WikiBackValues.gas, is_all=True, tg_id=self.tg_id))
        self.builder.button(text=f'🔍 Поиск {'Пути' if wiki_type == 'path' else 'ВД'}', callback_data=WikiSearchCall(type=wiki_type, tg_id=self.tg_id))
        self.builder.button(text=f'{'✅' if wiki_type == 'path' else ''} Пути', callback_data=WikiMenuCall(type='path', tg_id=self.tg_id))
        self.builder.button(text=f'{'✅' if wiki_type == 'ga' else ''} ВД', callback_data=WikiMenuCall(type='ga', tg_id=self.tg_id))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(1, 1, 2, 1).as_markup()