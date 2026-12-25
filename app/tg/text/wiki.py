from app.tg.text.base import Templates, BaseText
from app.validate.core import AnswerAllPathInfo, AnswerPathFullInfo, AnswerGAFullInfo, AnswerGASearchInfo

class PathText(BaseText):
    def __init__(self, data: AnswerAllPathInfo | AnswerPathFullInfo):
        self.data = data

    @property
    def all(self):
        return '📜 Все пути'

    def info(self, value: str | None = None):
        return self.html(f'{self.html(self.data.emodzi or '🎗️').escape().emoji(self.data.custom_emodzi_id)} {self.html(self.data.ga.name).escape()}') + self.html.joined([f'{s.number} - {self.html(s.name).escape()}' for s in sorted(self.data.seqs, key=lambda x: x.number)]).blockquote()

    @classmethod
    def search(cls, max_page: int, page: int, value: str, results: int = 0):
        if results == 0:
            return f'❌ По запросу «{cls.html(value).escape()}» ничего не найдено'
        return f'🔎 По запросу «{cls.html(value).escape()}» найдено путей: {results} {cls.page_text(page, max_page)}'
        

class GAText(BaseText):
    def __init__(self, data: AnswerGASearchInfo | AnswerGAFullInfo):
        self.data = data

    @property
    def all(self):
        return '📜 Все Великие Древние'

    def info(self, value: str | None = None):
        return self.html(f'{self.html(self.data.emodzi or '🏵').escape().emoji(self.data.custom_emodzi_id)} {self.html(self.data.name).escape()}')

    @classmethod
    def search(cls, max_page: int, page: int, value: str, results: int = 0):
        return f'🔎 По запросу "{cls.html(value).escape()}" найдены Великие Древние ({results} шт.) {cls.page_text(page, max_page)}' if results > 0 else '❌ Ничего не найдено'
    
class WikiText:
    path = PathText
    ga = GAText

    @classmethod
    def enter_search_value(self):
        return '✒️ Отправьте поисковой запрос'
    
    @classmethod
    def menu(self): 
        return '📚 Меню'
