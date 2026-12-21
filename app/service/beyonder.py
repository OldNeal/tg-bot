from datetime import datetime, timedelta

from app.service.base import BaseService, AnswerBody
from app.logic.beyonder import BeyonderLogic
from app.validate.text import RedactSeqTextValidate, UserTextValidate
from app.tg.text.beyonder import BeyonderText
from app.tg.buttons.beyonder import BeyonderIKB
from app.tg.callback.back_values import BeyonderBackValues
from app.tg.callback.wiki import WikiSearchCall
from app.tg.fsm.state import BeyonderState
from app.tg.fsm.utils import BeyonderFSM
from app.exception.beyonder import BeyonderMethodActionPointsError, BeyonderMethodActionStateError, BeyonderUpseqError

ADVANCEMENT_HISTORY_PER_PAGE = 5

class BeyonderService(BaseService):
    logic_class: type[BeyonderLogic] = BeyonderLogic
    logic: BeyonderLogic
    text_class: type[BeyonderText] = BeyonderText
    text: type[BeyonderText]
    ikb_class: type[BeyonderIKB] = BeyonderIKB
    IKB: BeyonderIKB
    fsm_class: type[BeyonderFSM] = BeyonderFSM
    fsm: BeyonderFSM

    async def info(self, purpose_tg_id: int | None = None, *, user_id: int | None = None):
        data = await self.logic.info(purpose_tg_id=purpose_tg_id, user_id=user_id)
        back_where = await self.fsm.get_value('back_where')
        reply_markup = self.IKB.info_card(data, where=back_where) if data.purpose and data.purpose.telegram else None
        if back_where and reply_markup is None:
            reply_markup = self.IKB.back(back_where)
        return await self.answer([
            AnswerBody(
                text=self.text(data).info,
                data=data,
                reply_markup=reply_markup
            )
        ])

    async def advancement_history(self, user_id: int, page: int, *, show_restore: bool = True):
        per_page = ADVANCEMENT_HISTORY_PER_PAGE
        data = await self.logic.advancement_history(user_id, page, per_page)
        max_page = max(1, (data.total + per_page - 1) // per_page)
        if page >= max_page:
            page = max_page - 1
            data = await self.logic.advancement_history(user_id, page, per_page)
        return await self.answer([
            AnswerBody(
                text=self.text.advancement_history(data, page, max_page),
                data=data,
                reply_markup=self.IKB.advancement_history(
                    user_id, page, max_page, show_restore=show_restore and user_id == self.user_id,
                ),
            )
        ])

    async def restore_advancement_history(self):
        result = await self.logic.restore_advancement_history()
        await self.callback.answer(f'Импортировано записей: {result.restored}')
        return await self.advancement_history(self.user_id, page=0, show_restore=False)

    async def start_method_action_study(self):
        await self.logic.study_method_action(0)
        await self.fsm.set_state(BeyonderState.method_action_study)
        await self.fsm.save_message(self.chat.id, self.message.message_id)
        return await self.answer([
            AnswerBody(
                text='✒️ Сколько очков активности потратить на изучение метода действия? Введите положительное целое число.',
                reply_markup=self.IKB.method_action_study_back(self.tg_id),
            )
        ])

    async def study_method_action_input(self):
        try:
            points = int((self.message.text or '').strip())
        except ValueError:
            raise BeyonderMethodActionPointsError() from None
        if points <= 0:
            raise BeyonderMethodActionPointsError()

        prompt_message = await self.fsm.get_message()
        if not prompt_message[0] or not prompt_message[1]:
            await self.fsm.set_state()
            await self.fsm.remove_message()
            raise BeyonderMethodActionStateError()

        data = await self.logic.study_method_action(points)
        return await self.answer([
            AnswerBody(
                text=self.text.method_action_studied(data),
                data=data,
                reply_markup=self.IKB.method_action_study_back(self.tg_id),
            )
        ])

    async def cancel_method_action_study(self, purpose_tg_id: int):
        await self.fsm.set_state()
        await self.fsm.remove_message()
        return await self.info(purpose_tg_id)

    async def drink(
        self,
        path_id: int | None = None,
        path_name: str | None = None,
        seq: int = 9,
        purpose_tg_id: int | None = None
    ):
        if path_id:
            data = await self.logic.drink(path_id=path_id)
        else:
            if path_name is None:
                return await self.answer([
                    AnswerBody(
                        text='Путь не указан. Нажмите кнопку ниже, чтобы найти его.',
                        reply_markup=self.IKB.builder.button(
                            text='🔍 Найти путь',
                            callback_data=WikiSearchCall(type='path', tg_id=self.tg_id),
                        ).as_markup(),
                    )
                ])
            data = await self.logic.drink(purpose_tg_id=purpose_tg_id, path_name=path_name, seq=seq)
        return await self.answer([
            AnswerBody(
                text=self.text(
                    RedactSeqTextValidate(
                        seq_name=data.new.seq,
                        path_name=data.new.path,
                        name=self.text.answer_user_name(data.purpose)
                    )
                ).drink,
                data=data
            )
        ])

    async def upseq(
        self,
        seq: int | None = None,
        path_name: str | None = None,
        path_id: int | None = None,
        purpose_tg_id: int | None = None,
    ):  
        info = await self.logic.time_info(purpose_tg_id=purpose_tg_id, to_raise=not await self.fsm.get_value('is_admin', self.is_admin))
        if self.is_admin:
            await self.fsm.update_data(is_admin=self.is_admin, seq=seq)
        elif info.total_seconds == 0:
            if info.user.user_id != self.user_id:
                raise BeyonderUpseqError()
        if path_id is not None:
            path = await self.logic.path(id=path_id)
        else:
            current_path_name = path_name or info.beyonder.path_name
            path = await self.logic.path(name=current_path_name)
        ga = await self.logic.ga(id=path.ga.ga_id)
        paths = ga.paths
        if not any(item.path_id == path.path_id for item in paths):
            paths = [*paths, path]
        return await self.answer([
            AnswerBody(
                text=(
                    f'🚀 Подтвердите продвижение {self.text.user_mention(info.purpose)} '
                    f'по пути «{path.name}»'
                    + (f' до последовательности {seq}' if seq is not None else '')
                ),
                data=info,
                reply_markup=self.IKB.confirm_upseq(
                    paths,
                    path.path_id,
                    info.purpose.telegram.tg_id
                    if info.purpose and info.purpose.telegram
                    else purpose_tg_id or self.purpose.id,
                    seq,
                ),
            )
        ])

    async def confirm_upseq(self, seq: int | None = None, path_id: int | None = None, purpose_tg_id: int | None = None):
        path = await self.logic.path(id=path_id) if path_id is not None else None
        self.logic.redact_kwargs(is_admin=await self.fsm.get_value('is_admin', False))
        data = await self.logic.upseq(
            purpose_tg_id=purpose_tg_id,
            path_name=path.name if path else None,
            seq=await self.fsm.get_value('seq', seq),
        )
        await self.fsm.remove_value('seq')
        await self.fsm.remove_value('is_admin')
        return await self.answer([
            AnswerBody(
                text=self.text(
                    RedactSeqTextValidate(
                        seq_name=data.new.seq,
                        path_name=data.new.path,
                        name=self.text.answer_user_name(data.purpose)
                    )
                ).upseq,
                data=data
            )
        ])

    async def cancel_upseq(self):
        return await self.answer([
            AnswerBody(text='❌ Продвижение отменено.')
        ])

    async def dowseq(self, seq: int | None = None, path_name: str | None = None, purpose_tg_id: int | None = None):
        data = await self.logic.dowseq(purpose_tg_id=purpose_tg_id, path_name=path_name, seq=seq)
        return await self.answer([
            AnswerBody(
                text=self.text(
                    RedactSeqTextValidate(
                        seq_name=data.new.seq,
                        path_name=data.new.path,
                        name=self.text.answer_user_name(data.purpose)
                    )
                ).downseq,
                data=data
            )
        ])

    async def kill(self, purpose_tg_id: int | None = None, is_admin: bool = False):
        data = await self.logic.info(purpose_tg_id=purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text(data).kill(
                    self.tg_id,
                    is_admin=is_admin and self.tg_id_in_admins
                ),
                data=data,
                reply_markup=self.IKB.accert_kill(purpose_tg_id or self.purpose.id)
            )
        ])

    async def accert_kill(self, purpose_tg_id: int):
        data = await self.logic.kill(
            purpose_tg_id=purpose_tg_id,
            is_admin=self.tg_id_in_admins
        )
        return await self.answer([
            AnswerBody(
                text=self.text(UserTextValidate(name=self.text.answer_user_name(data.purpose))).accert_kill,
                data=data
            )
        ])

    async def cancel_kill(self, purpose_tg_id: int):
        data = await self.logic.info(purpose_tg_id=purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text(data).cancel_kill,
                data=data
            )
        ])

    async def time_info(self, purpose_tg_id: int | None = None):
        data = await self.logic.time_info(purpose_tg_id=purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text.time_info(data),
                data=data,
                reply_markup=self.IKB.time_info(purpose_tg_id, data.total_seconds <= 0 and data.is_upseq) if not purpose_tg_id is None else None
            )
        ])

    async def time_redact(self, duration: timedelta, purpose_tg_id: int | None = None):
        data = await self.logic.time_redact(duration=duration, purpose_tg_id=purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text(data).time_redact,
                data=data
            )
        ])

    async def time_replace(self, datetime_arg: datetime, purpose_tg_id: int | None = None):
        data = await self.logic.time_replace(datetime_arg=datetime_arg, purpose_tg_id=purpose_tg_id)
        return await self.answer([
            AnswerBody(
                text=self.text(data).time_replace,
                data=data
            )
        ])

    async def list(self, path_id: int | None = None, page: int | None = None, where: str | None = None, *, context_ref: str | None = None):
        if context_ref is not None:
            context = await self.fsm.recall_navigation(context_ref)
            if context is None:
                return await self.callback.answer('Список устарел. Откройте его заново.', show_alert=True)
            path_id, where = context['path_id'], context['where']
        page = page if page is not None else await self.fsm.get_value('page', 0)
        path_id = path_id if path_id is not None else await self.fsm.get_value('path_id')
        data = await self.logic.list(path_id, page=page)
        max_page = data.page.max
        page = data.page.number
        await self.fsm.update_data(back_where=BeyonderBackValues.list, page=page, path_id=path_id)
        context_ref = await self.fsm.remember_navigation(path_id=data.path.path_id, where=where)
        current_page = ([data.ga] if data.ga and page == 0 else []) + data.beyonders
        return await self.answer([
            AnswerBody(
                text=self.text(data).list(max_page, page, data.count),
                data=data,
                reply_markup=self.IKB.list(
                    current_page,
                    page,
                    max_page,
                    data.path.path_id,
                    where=where, context_ref=context_ref
                )
            )
        ])
