from json import dumps

from app.tg.text.base import BaseText
from app.tg.text.utils import TextHTML
from app.core.schemas import InventoryStackInfo
from app.validate.core import AnswerInventory, AnswerItemChange, AnswerItems, AnswerUserBody, ItemInfo, Page
from app.validate.item_action import ItemActionArgument, ItemActionDraft, ItemActionMetadata


class ItemText(BaseText):
    @classmethod
    def action_quantity(cls, item: ItemInfo, maximum: int, *, is_reply: bool) -> str:
        text = f'{cls._item_name(item)}\nВведите количество для использования, от 1 до {maximum}.'
        if is_reply:
            text += '\nОтветьте на это сообщение.'
        return text

    @classmethod
    def action_confirmation(cls, draft: ItemActionDraft, users: dict[int, AnswerUserBody]) -> str:
        action = draft.metadata
        title = TextHTML(action.button_text.strip()[:120].rstrip('?')).escape()
        emoji = TextHTML(action.button_emoji or '📦').escape()
        heading = f'{emoji} {title}?'
        sections = [f'{heading}\nКоличество: {draft.quantity} шт.']
        if action.description:
            sections.append(TextHTML(action.description[:500]).escape())

        details = []
        budget = 3000
        for key, parameter in action.arguments.items():
            if key not in draft.values:
                continue
            value = draft.values[key]
            label = TextHTML((parameter.name or key)[:100]).escape()
            if parameter.is_user and isinstance(value, int) and value in users:
                user = users[value]
                name = TextHTML(cls.answer_user_name(user)[:120]).escape()
                if user.telegram:
                    name = name.openmessage(user.telegram.tg_id)
                elif user.discord:
                    name = name.href(f'https://discord.com/users/{user.discord.ds_id}')
                rendered = name
            elif isinstance(value, bool):
                rendered = 'Да' if value else 'Нет'
            else:
                raw = value if isinstance(value, str) else dumps(value, ensure_ascii=False)
                rendered = TextHTML(raw if len(raw) <= 1200 else f'{raw[:1199]}…').escape()
            line = f'{label}: {rendered}'
            if len(line) > budget:
                details.append('…')
                break
            details.append(line)
            budget -= len(line) + 1
        if details:
            sections.append(cls.html.separator().join(details).blockquote())
        return cls.html.separator(n=2).join(sections)

    @classmethod
    def action_prompt(
        cls, action: ItemActionMetadata, argument: tuple[str, ItemActionArgument] | None,
        *, step: int, is_reply: bool, instruction: str | None = None,
    ) -> str:
        if argument is None:
            title = TextHTML(action.button_text.strip()).escape().bold()
            emoji = TextHTML(action.button_emoji or '📦').escape()
            heading = [f'{emoji} {title}']
            if action.description:
                heading.append(TextHTML(action.description).escape())
            return '\n'.join(heading)

        key, parameter = argument
        label = TextHTML(parameter.name or key).escape()
        total = len(action.arguments)
        progress = f' [{step}/{total}]' if total > 1 else ''
        if parameter.is_user:
            sections = [f'👤 {label}{progress}']
            if parameter.description:
                sections.append(TextHTML(parameter.description).escape().blockquote())
            sections.append(instruction or '🔎 Как найти пользователя?')
            return cls.html.separator(n=2).join(sections)

        has_options = bool(parameter.options())
        if has_options:
            prompt = [f'🔘 Выберите значение для «{label}»']
        else:
            instruction = TextHTML(parameter.prompt).escape() if parameter.prompt else f'Введите значение для «{label}»'
            prompt = [f'✒️ {instruction}']
        prompt[0] += progress
        if parameter.description and (not parameter.prompt or has_options):
            prompt.append(TextHTML(parameter.description).escape())
        if is_reply and not has_options:
            prompt.append('Ответьте на это сообщение.')
        return '\n'.join(prompt)

    @classmethod
    def action_done(cls, action: ItemActionMetadata, data: AnswerItemChange, quantity: int = 1) -> str:
        name = TextHTML(action.button_text.strip()).escape()
        return f'✅ Выполнено действие «{name}» для предмета {cls._item_name(data.item)} × {quantity}.'

    @classmethod
    def _item_name(cls, item: ItemInfo):
        return f'{item.emodzi or "📦"} {TextHTML(item.name).escape()}'

    @classmethod
    def inventory(cls, data: AnswerInventory):
        if not data.items:
            return '🎒 Инвентарь пуст'

        page_text = (
            cls.page_text(data.page.number, data.page.max)
            if data.page else ''
        )
        return f'🎒 Инвентарь {page_text}'.rstrip()

    @classmethod
    def items(cls, data: AnswerItems):
        if not data.items:
            return '📦 Предметов нет'

        page_text = (
            cls.page_text(data.page.number, data.page.max)
            if data.page else ''
        )
        return f'📦 Предметы {page_text}'.rstrip()

    @classmethod
    def use_selection(cls, page: Page | None, *, has_items: bool):
        if not has_items:
            if page is not None and page.max > 1:
                return f'🎒 На этой странице нет предметов для использования {cls.page_text(page.number, page.max)}'
            return '🎒 В инвентаре нет предметов для использования'
        page_text = cls.page_text(page.number, page.max) if page else ''
        return f'🎒 Выберите предмет для использования {page_text}'.rstrip()

    @classmethod
    def use_actions(cls, item: ItemInfo):
        return f'{cls._item_name(item)}\n\n🔎 Выберите действие'

    @classmethod
    def item_info(cls, item: ItemInfo):
        lines = [
            f'🏷 ID: {item.item_id}',
            f'🔖 Тег: {TextHTML(item.tag).escape()}',
            f'📃 Описание: {TextHTML(item.description).escape() if item.description and len(item.description) > 0 else '❌'}'
        ]
        if item.quantity is not None:
            lines.append(f'📦 В наличии: {item.quantity}')
        return f'{cls._item_name(item)}' + cls.html.separator().joined(lines).blockquote()

    @classmethod
    def enter_quantity(cls, action: str, item: ItemInfo):
        verb = 'выдать' if action == 'give' else 'забрать'
        return f'✒️ Введите количество предмета «{TextHTML(item.name).escape()}», которое нужно {verb}.'

    @classmethod
    def transfer_selection(cls, data: AnswerInventory, recipient_tg_id: int | None):
        if not data.items:
            return cls.inventory(data)

        recipient = f' получателю <code>{recipient_tg_id}</code>' if recipient_tg_id is not None else ''
        return f'{cls.inventory(data)}\n\n🎁 Выберите предмет для передачи{recipient}'

    @classmethod
    def enter_transfer(cls):
        return '✒️ Введите количество предмета'

    @classmethod
    def transfer_recipient_fields(cls, quantity: int, *, is_letter: bool = False):
        heading = '✉️ Отправка письма' if is_letter else f'🎁 К передаче {quantity} шт.'
        return f'{heading}\n\n🔎 Выберите способ поиска получателя'

    @classmethod
    def transfer_recipient_message(cls, quantity: int, *, is_letter: bool = False):
        heading = '✉️ Отправка письма' if is_letter else f'🎁 К передаче {quantity} шт.'
        return (
            f'{heading}\n\n'
            '💬 Ответьте на сообщение получателя любым текстом '
            'или перешлите его сообщение сюда'
        )

    @classmethod
    def action_user_message(cls) -> str:
        return '💬 Ответьте на сообщение пользователя или перешлите его сюда'

    @classmethod
    def item_transferred(cls, data: AnswerItemChange, quantity: int):
        return f'✅ Передано {quantity} шт. предмета {cls._item_name(data.item)} игроку {cls.user_mention(data.purpose)}'

    @classmethod
    def item_changed(cls, data: AnswerItemChange, action: str, quantity: int | None = None):
        purpose = data.purpose or data.user
        verb = 'Выдано' if action == 'give' else 'Отобрано'
        item = data.item
        text = (
            f'✅ {verb} {quantity or 1} шт. предмета '
            f'{cls._item_name(item)} для {cls.user_mention(purpose)}'
        )
        return text
