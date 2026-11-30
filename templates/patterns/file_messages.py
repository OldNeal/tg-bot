from app.tg.text.base import Templates


class FeatureFileText:
    def __init__(self, path: str):
        self.notices = Templates(templates_file_path=path)

    def notice(self, count: int) -> str:
        return self.notices.random().format(count=count)
