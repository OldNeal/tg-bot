from html import escape
from base64 import urlsafe_b64encode, urlsafe_b64decode
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.exceptions import TelegramBadRequest

from app.service.base import AnswerBody
from app.tg.callback.base import MenuCall
from app.tg.callback.organ import OrganCardContextCall, OrganInfoCall
from app.tg.callback.main import MainInfoByIdCall
from app.exception.args import UserSearchValueError
from app.exception.organ import ALreadyMemberError, OrganPermissioError
from app.tg.buttons.recruit import RecruitIKB
from app.tg.callback.recruit import RecruitCall
from app.tg.text.organ import chronicle_date
from app.tg.text.main import MainText
from app.tg.fsm.state import OrganState
from app.tg.user_search import USER_SEARCH_FIELDS, parse_user_search


def compact(value):
    return urlsafe_b64encode(UUID(value).bytes).decode().rstrip('=')


def expand(value):
    return str(UUID(bytes=urlsafe_b64decode(value + '==')))


SCOPES = {
    'i': ('📨 Входящие приглашения', 'invitation', 'incoming'),
    'o': ('📤 Отправленные приглашения', 'invitation', 'outgoing'),
    'n': ('📨 Приглашения организации', 'invitation', 'organization'),
    'a': ('📝 Мои заявки', 'application', 'outgoing'),
    'b': ('📝 Заявки в организацию', 'application', 'organization'),
}


def button(service, text, action, scope='i', ref='0', page=0):
    return InlineKeyboardButton(text=text, callback_data=RecruitCall(
        tg_id=service.tg_id, action=action, scope=scope, ref=ref, page=page,
    ).pack())


async def show(service, text, rows):
    return await service.answer([AnswerBody(text=text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))])


def card_back(tg_id, scope, ref):
    target, _, context_ref = ref.partition('.')
    if scope == 'p':
        return MainInfoByIdCall(user_id=int(target), tg_id=tg_id)
    if context_ref:
        return OrganCardContextCall(organ_id=int(target), context_ref=context_ref, tg_id=tg_id)
    return OrganInfoCall(organ_id=int(target), tg_id=tg_id)


async def show_choices(service, scope, page=0, context_ref=None, criteria=None):
    if context_ref:
        context = await service.fsm.recall_navigation(context_ref)
        if context is None or context.get('recruit_scope') != scope:
            return await service.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
        criteria = context.get('criteria')
    permissions = await service.logic.button_permissions()
    if scope == 'n':
        if not permissions.is_invite or not permissions.is_organ_invitation_list:
            raise OrganPermissioError()
        if criteria:
            data = await service.logic.users_search(page=page, without_organ=True, **criteria)
        else:
            data = await service.logic.recruit_users(page)
        entries = data.users
        title = MainText.users_search_results if criteria else MainText.users_list
        heading = title(data.count, data.page.number, data.page.max)
    else:
        if permissions.is_member:
            raise ALreadyMemberError()
        if criteria:
            data = await service.logic.search(criteria, page=page, applications_only=True)
            heading = service.text.search(criteria, data.count, data.page.number, data.page.max)
        else:
            data = await service.logic.list(page=page, applications_only=True)
            heading = service.text.application_choices(data.count, data.page.number, data.page.max)
        entries = data.organs
    context_ref = await service.fsm.remember_navigation(recruit_scope=scope, criteria=criteria)
    keyboard = RecruitIKB(service.tg_id).choices(
        scope, entries, data.page.number, data.page.max, context_ref, is_search=bool(criteria),
    )
    return await service.answer([AnswerBody(text=heading, reply_markup=keyboard)])


async def recruit_search_input(service):
    scope = await service.fsm.get_value('recruit_search_scope')
    field = await service.fsm.get_value('recruit_search_field')
    if scope == 'n' and field in USER_SEARCH_FIELDS:
        criteria = parse_user_search(field, service.message.text)
    elif scope == 'a':
        criteria = (service.message.text or '').strip()
        if not criteria:
            raise UserSearchValueError()
    else:
        return
    saved_message = await service.fsm.get_message()
    result = await show_choices(service, scope, criteria=criteria)
    await service.fsm.set_state()
    await service.fsm.remove_message()
    if saved_message[0] is not None and saved_message[1] is not None:
        try:
            await service.bot.delete_message(*saved_message)
        except TelegramBadRequest as error:
            if 'message to delete not found' not in error.message.lower():
                raise
    return result


async def recruit_dispatch(service, call):
    await service.clear_input()
    action, scope, ref, page = call.action, call.scope, call.ref, call.page
    if await service.fsm.get_state() == OrganState.recruit_search.state:
        await service.fsm.set_state()
    if action == 'menu':
        rows = [[button(service, SCOPES[key][0], 'list', key)] for key in ('i', 'o', 'a')]
        rows.append([InlineKeyboardButton(text='↩️ В меню', callback_data=MenuCall(where='organ', tg_id=service.tg_id).pack())])
        return await show(service, '<b>📨 Приглашения и заявки</b>', rows)
    if action == 'org_menu':
        permissions = await service.logic.button_permissions()
        rows = []
        if permissions.is_organ_invitation_list:
            rows.append([button(service, SCOPES['n'][0], 'list', 'n')])
        if permissions.is_review_application:
            rows.append([button(service, SCOPES['b'][0], 'list', 'b')])
        if permissions.is_member and permissions.organ_id:
            rows.append([InlineKeyboardButton(text='↩️ К организации', callback_data=OrganInfoCall(
                organ_id=permissions.organ_id, tg_id=service.tg_id).pack())])
        else:
            rows.append([InlineKeyboardButton(text='↩️ В меню', callback_data=MenuCall(where='organ', tg_id=service.tg_id).pack())])
        return await show(service, '<b>📨 Приглашения и заявки</b>', rows)
    if action == 'list':
        title, kind, core_scope = SCOPES[scope]
        data = await getattr(service.logic, kind + '_list')(core_scope, page)
        entries = data.invitations if kind == 'invitation' else data.applications
        heading = f'<b>{title}</b>'
        if data.page.max > 1:
            heading += f' {service.text.page_text(data.page.number, data.page.max)}'
        lines = [heading]
        rows = []
        for entry in entries:
            ident = entry.invitation_id if kind == 'invitation' else entry.application_id
            user = entry.inviter_user_id if scope == 'i' else (
                entry.recipient_user_id if kind == 'invitation' else entry.applicant_user_id)
            label = f'{entry.organ_name} · ID {user}'
            lines.append(f'{len(lines)}. {escape(label)}')
            rows.append([button(service, f'{len(lines)-1}. {label[:45]}', 'item', scope, compact(ident), page)])
        if not entries:
            lines.append('📭 Записей пока нет')
        nav = []
        if page > 0:
            nav.append(button(service, '⬅️', 'list', scope, page=page-1))
        if page + 1 < data.page.max:
            nav.append(button(service, '➡️', 'list', scope, page=page+1))
        if nav:
            rows.append(nav)
        if scope in ('a', 'n'):
            permissions = await service.logic.button_permissions()
            if (scope == 'a' and not permissions.is_member) or (scope == 'n' and permissions.is_invite):
                rows.append([button(service, '➕ Подать заявку' if scope == 'a' else '➕ Пригласить игрока', 'choices', scope)])
        rows.append([button(service, '↩️ Назад', 'org_menu' if scope in ('n', 'b') else 'menu')])
        return await show(service, heading + '\n\n' + '\n'.join(lines[1:]), rows)
    if action == 'choices' and scope in ('a', 'n'):
        return await show_choices(service, scope, page, None if ref == '0' else ref)
    if action == 'search_fields' and scope in ('a', 'n'):
        if scope == 'n':
            return await service.answer([AnswerBody(
                text=MainText.users_search_fields(), reply_markup=RecruitIKB(service.tg_id).search_fields(scope),
            )])
        ref = 'organ'
        action = 'search_field'
    if action == 'search_field' and scope in ('a', 'n'):
        if scope == 'n' and ref not in USER_SEARCH_FIELDS:
            return await show(service, '❌ Критерий поиска не найден.', [[button(service, '↩️ Назад', 'search_fields', scope)]])
        text = MainText.users_search_input(ref) if scope == 'n' else '✒️ Введите название организации или его часть'
        result = await show(service, text, [[button(service, '↩️ Назад', 'search_fields' if scope == 'n' else 'choices', scope)]])
        prompt = result[0]
        await service.fsm.save_message(prompt.chat.id, prompt.message_id)
        await service.fsm.update_data(recruit_search_scope=scope, recruit_search_field=ref)
        await service.fsm.set_state(OrganState.recruit_search)
        return result
    if action in ('invite', 'apply'):
        target, _, context_ref = ref.partition('.')
        if not target.isdecimal() or len(target) > 10 or not 1 <= int(target) <= 2_147_483_647:
            return await show(service, '❌ Проверьте ID.', [[button(service, '↩️ Назад', 'menu')]])
        text = f'📨 Пригласить игрока ID {target} в организацию?' if action == 'invite' else f'📝 Подать заявку в организацию №{target}?'
        if scope in ('p', 'g'):
            back = InlineKeyboardButton(text='❌ Отмена', callback_data=card_back(service.tg_id, scope, ref).pack())
        elif scope in ('a', 'n'):
            back = button(service, '❌ Отмена', 'choices', scope, context_ref or '0', page)
            ref = target
        else:
            back = button(service, '❌ Отмена', 'menu')
        return await show(service, text, [[button(service, '✅ Подтвердить', 'do_' + action, scope, ref, page), back]])
    if action in ('do_invite', 'do_apply'):
        target = int(ref.partition('.')[0])
        if action == 'do_invite':
            await service.logic.invitation_create(target)
            text = '✅ Приглашение отправлено.'
        else:
            await service.logic.application_create(target)
            text = '✅ Заявка отправлена.'
        if scope in ('p', 'g'):
            label = '↩️ К карточке' if scope == 'p' else '↩️ К организации'
            back = InlineKeyboardButton(text=label, callback_data=card_back(service.tg_id, scope, ref).pack())
        elif scope in ('a', 'n'):
            back = button(service, '↩️ К списку', 'list', scope)
        else:
            back = button(service, '↩️ В меню', 'menu')
        return await show(service, text, [[back]])
    if action == 'item':
        title, kind, _ = SCOPES[scope]
        item = await getattr(service.logic, kind + '_get')(expand(ref))
        user = item.inviter_user_id if scope == 'i' else (
            item.recipient_user_id if kind == 'invitation' else item.applicant_user_id)
        expires = chronicle_date(item.expires_at, detailed=True)
        details = [
            f'🏛 Организация: {escape(item.organ_name)}',
            f'👤 ID игрока: {user}',
            f'⏳ Действует до: {escape(expires)} МСК',
        ]
        text = f'<b>{title}</b>\n<blockquote>' + '\n'.join(details) + '</blockquote>'
        choices = [('✅ Принять', 'accept'), ('❌ Отклонить', 'decline')] if scope in ('i', 'b') else [('🗑 Отозвать', 'revoke')]
        rows = []
        if scope != 'n' or item.inviter_user_id == service.user_id:
            rows.append([button(service, label, 'c' + operation[0], scope, ref, page) for label, operation in choices])
        rows.append([button(service, '↩️ Назад', 'list', scope, page=page)])
        return await show(service, text, rows)
    if action in ('ca', 'cd', 'cr'):
        operation = {'ca': 'accept', 'cd': 'decline', 'cr': 'revoke'}[action]
        label = {'accept': 'Принять', 'decline': 'Отклонить', 'revoke': 'Отозвать'}[operation]
        subject = 'приглашение' if SCOPES[scope][1] == 'invitation' else 'заявку'
        return await show(service, f'{label} {subject}?', [[button(service, '✅ Подтвердить', 'x' + operation[0], scope, ref, page), button(service, '❌ Отмена', 'item', scope, ref, page)]])
    if action in ('xa', 'xd', 'xr'):
        kind = SCOPES[scope][1]
        await getattr(service.logic, kind + '_action')(expand(ref), {'xa': 'accept', 'xd': 'decline', 'xr': 'revoke'}[action])
        if action == 'xa' and scope == 'i':
            return await service.my_organ()
        subject = 'Приглашение' if kind == 'invitation' else 'Заявка'
        result = {'xa': 'принята', 'xd': 'отклонено' if kind == 'invitation' else 'отклонена',
                  'xr': 'отозвано' if kind == 'invitation' else 'отозвана'}[action]
        text = f'✅ {subject} {result}'
        return await show(service, text, [[button(service, '↩️ К списку', 'list', scope)]])
