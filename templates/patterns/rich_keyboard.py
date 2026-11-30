from html import escape

from pydantic import HttpUrl

from app.tg.buttons.text import TextKeyboardButton, TextKeyboardMarkup
from app.tg.text.utils import TextHTML


def rich_link(heading: str, label: str, url: HttpUrl) -> TextHTML:
    keyboard = TextKeyboardMarkup([
        TextKeyboardButton(text=escape(label), url=escape(str(url), quote=True))
    ])
    return TextHTML(heading).escape().bold() + keyboard.as_makrup()
