from html import escape
from base64 import urlsafe_b64encode, urlsafe_b64decode
from uuid import UUID

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.service.base import AnswerBody
from app.tg.callback.base import MenuCall
from app.tg.callback.organ import OrganInfoCall
from app.tg.callback.recruit import RecruitCall, RecruitDeep
from app.tg.text.organ import chronicle_date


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


async def recruit_dispatch(service, call):
    entry = RecruitDeep(action=call.action, ref=call.ref) if call.action in ('menu', 'org_menu', 'invite', 'apply') else None
    if await service.require_private(entry):
        return
    await service.clear_input()
    action, scope, ref, page = call.action, call.scope, call.ref, call.page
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
        rows.append([button(service, '↩️ Назад', 'org_menu' if scope in ('n', 'b') else 'menu')])
        return await show(service, heading + '\n\n' + '\n'.join(lines[1:]), rows)
    if action in ('invite', 'apply'):
        if not ref.isdecimal() or len(ref) > 10 or not 1 <= int(ref) <= 2_147_483_647:
            return await show(service, '❌ Проверьте ID.', [[button(service, '↩️ Назад', 'menu')]])
        text = f'📨 Пригласить игрока ID {ref}?' if action == 'invite' else f'📝 Подать заявку в организацию №{ref}?'
        return await show(service, text, [[button(service, '✅ Подтвердить', 'do_' + action, scope, ref), button(service, '❌ Отмена', 'menu')]])
    if action in ('do_invite', 'do_apply'):
        if action == 'do_invite':
            await service.logic.invitation_create(int(ref))
            text = '✅ Приглашение отправлено.'
        else:
            await service.logic.application_create(int(ref))
            text = '✅ Заявка отправлена.'
        return await show(service, text, [[button(service, '↩️ В меню', 'menu')]])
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
