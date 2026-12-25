from app.tg.text.base import BaseText


class PromoCodeText(BaseText):
    @classmethod
    def cancelled(cls):
        return cls.html('✅ Отмена произошла успешно')

    @classmethod
    def input_prompt(cls, field: str):
        prompts = {
            'code': '✒️ Введите код промокода без пробелов',
            'items': '🎒 Выберите предметы из инвентаря',
            'total_activation_limit': '🔢 Введите общий лимит активаций — целое число больше нуля',
            'user_activation_limit': '👤 Введите лимит активаций на игрока — целое число больше нуля',
            'activation_cooldown_seconds': (
                cls.html('⏳ Введите интервал между активациями, например ')
                + cls.html('7d8h6m1s').code()
            ),
        }
        return cls.html(prompts[field])

    @classmethod
    def reward_name(cls, item):
        emoji = cls.html(item.get('emodzi') or '📦').escape().emoji(item.get('custom_emodzi_id'))
        name = cls.html(item['name']).escape()
        return cls.html(f'{emoji} {name}')

    @classmethod
    def inventory(cls, data, selected):
        page = cls.page_text(data.page.number, data.page.max) if data.page else ''
        lines = [
            f'🎒 Предметы промокода {page}'.rstrip(),
            'Выберите предмет и введите количество. Можно добавить несколько предметов, затем нажмите «Готово».',
        ]
        if not data.items:
            lines.append('🎒 Инвентарь пуст')
        text = cls.html.separator().join(lines)
        if selected:
            items = cls.html.separator().join([
                f'{cls.reward_name(item)} × {item["quantity"]}' for item in selected
            ])
            text += cls.html.separator(n=2) + cls.html.separator().join([
                '📦 Добавленные предметы', items.blockquote(),
            ])
        return cls.html(text)

    @classmethod
    def buff_line(cls, buff):
        def get(key, default=None):
            return buff.get(key, default) if isinstance(buff, dict) else getattr(buff, key, default)
        name = cls.html(get('name') or get('definition')).escape()
        bonus = cls.html(get('bonus') or str(get('magnitude', 1))).escape()
        duration = cls.format_duration(get('duration_seconds')) if get('duration_seconds') is not None else 'без ограничения срока'
        uses = f'применений: {get("uses")}' if get('uses') is not None else 'без ограничения применений'
        return cls.html(f'✨ {name}: {bonus}, {duration}, {uses}')

    @classmethod
    def buff_catalog(cls, selected, empty=False):
        text = cls.html('✨ Выберите эффект из каталога. Повторный выбор изменит его параметры.')
        if empty:
            text += cls.html.separator() + cls.html('Нет доступных личных эффектов.')
        if selected:
            text += cls.html.separator(n=2) + cls.html.separator().join([cls.buff_line(b) for b in selected]).blockquote()
        return text

    @classmethod
    def enter_buff(cls, entry):
        name = cls.html(entry['name']).escape()
        description = cls.html(entry['description']).escape()
        return cls.html(f'✨ {name}\n{description}\n\nВведите через пробел величину в целых очках (от 1 до 1000000), срок и число применений. Например: 1 7d 10. Знак - означает отсутствие ограничения: 1 - 10 — без срока, 1 7d - — без ограничения применений, 1 - - — без обоих ограничений. При задании обоих эффект закончится по первому из них.')

    @classmethod
    def enter_quantity(cls, item):
        name = cls.html(item.name).escape()
        return cls.html.separator(n=2).join([
            f'✒️ Введите количество предмета «{name}» для одной активации промокода',
            f'📦 В наличии: {item.quantity} шт.',
        ])

    @classmethod
    def activation_confirmation(cls, code):
        code_text = cls.html(code).escape().code()
        return cls.html(f'🎟 Активировать промокод {code_text}?')

    @classmethod
    def duration(cls, seconds):
        if not seconds:
            return cls.html('без интервала')
        return cls.format_duration(seconds)

    @classmethod
    def confirmation(cls, values, rewards, buffs=None):
        selected = {item['item_id']: item for item in rewards}
        activation_limit = values['total_activation_limit']
        reward_names = {
            item['item_id']: cls.reward_name(selected.get(item['item_id'], {
                'name': str(item['item_id']),
            }))
            for item in values['items']
        }
        items = cls.html.separator().join([
            f'{reward_names[item["item_id"]]} × {item["quantity"]}'
            for item in values['items']
        ])
        totals = cls.html.separator().join([
            f'{reward_names[item["item_id"]]} × {item["quantity"] * activation_limit}'
            for item in values['items']
        ])
        code = cls.html(values['code']).escape().code()
        settings = cls.html.separator().join([
            f'🏷 Код: {code}',
            f'🔢 Всего активаций: {values["total_activation_limit"]}',
            f'👤 Активаций на игрока: {values["user_activation_limit"]}',
            f'⏳ Интервал: {cls.duration(values["activation_cooldown_seconds"])}',
        ])
        summary = cls.html.separator().join(['🎟 Создать промокод?', settings.blockquote()])
        reward_section = cls.html.separator().join(['📦 Предметы на одну активацию', items.blockquote()])
        total_section = cls.html.separator().join([
            f'📦 Всего нужно на {activation_limit} активаций', totals.blockquote(),
        ])
        sections = [summary]
        if values['items']:
            sections.extend([reward_section, total_section])
        if buffs:
            sections.append(cls.html.separator().join(['✨ Эффекты на одну активацию', cls.html.separator().join([cls.buff_line(b) for b in buffs]).blockquote()]))
        return cls.html.separator(n=2).join(sections)

    @classmethod
    def activated(cls, activation):
        lines = []
        for item in activation.items:
            reward = {
                'name': item.name,
                'emodzi': item.emodzi,
                'custom_emodzi_id': item.custom_emodzi_id,
            }
            lines.append(f'{cls.reward_name(reward)} × {item.quantity}')
        lines.extend(cls.buff_line(b) for b in getattr(getattr(activation, 'promo_code', None), 'buffs', []))
        rewards = cls.html.separator().join(lines) if lines else cls.html('Наград нет')
        return cls.html.separator(n=2).join([
            '✅ Промокод активирован',
            cls.html.separator().join(['🎁 Полученные награды', rewards.blockquote()]),
        ])

    @classmethod
    def info(cls, promo):
        rewards = cls.html.separator(sep=', ').join([
            f'#{item.sketch_id} × {item.quantity}' for item in promo.items
        ])
        code = cls.html(promo.code).escape().code()
        details = cls.html.separator().join([
            f'📦 Предметы: {rewards or "❌"}',
            '✨ Эффекты: ' + (cls.html.separator(sep=', ').join([cls.buff_line(b) for b in promo.buffs]) or '❌'),
            f'🔢 Активаций: {promo.total_activation_count} / {promo.total_activation_limit or "∞"}',
            f'👤 Лимит на игрока: {promo.user_activation_limit or "∞"}',
            f'⏳ Интервал: {cls.duration(promo.activation_cooldown_seconds)}',
        ])
        return cls.html.separator().join([f'🎟 {code}', details.blockquote()])

    @classmethod
    def listing(cls, data, page):
        if not data.items:
            return cls.html('🎟 У вас нет промокодов')
        return cls.html.separator(n=2).join([
            f'🎟 Ваши промокоды • {page + 1}',
            *[cls.info(item) for item in data.items],
        ])
