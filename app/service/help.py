from aiogram.enums import ChatType

from app.core.schemas import SettingGroupMetadata, SettingParametrMetadata, SettingTypeMetadata
from app.service.base import BaseService, AnswerBody
from app.logic.main import MainLogic
from app.tg.text.help import HelpText
from app.tg.buttons.help import HelpIKB
from app.tg.fsm.utils import FSMUtils

class HelpService(BaseService):
    logic_class: type[MainLogic] = MainLogic
    logic: MainLogic
    text_class: type[HelpText] = HelpText
    text: type[HelpText]
    ikb_class: type[HelpIKB] = HelpIKB
    IKB: HelpIKB
    fsm: FSMUtils

    async def main(self):
        return await self.answer([
            AnswerBody(
                text=self.text.main(),
                reply_markup=self.IKB.main(),
            )
        ])

    async def cmds(self):
        private = self.chat.type == ChatType.PRIVATE
        return await self.answer([
            AnswerBody(
                text=self.text.cmds(private=private, admin=private and self.tg_id_in_admins),
                reply_markup=self.IKB.cmds(),
            )
        ])

    async def beyonder_sistem(self):
        data = await self.logic.beyonder_sistem_info()
        return await self.answer([
            AnswerBody(
                text=self.text.beyonder_sistem(data),
                data=data,
                reply_markup=self.IKB.beyonder_sistem(),
            )
        ])

    async def settings_help(self, setting_type: str | None = None, group_tag: str | None = None):
        data = await self.logic.settings_metadata()
        types = {
            tag: SettingTypeMetadata.model_validate(data.type_info[tag])
            for tag in data.types
        }
        if setting_type not in types:
            setting_type = next(iter(types), None)

        parameters = [
            SettingParametrMetadata.model_validate(parameter)
            for parameter in data.types.get(setting_type, {}).values()
            if not parameter['is_hidden']
        ]
        used_groups = {parameter.group for parameter in parameters}
        groups = {
            tag: SettingGroupMetadata.model_validate(group)
            for tag, group in data.groups.items()
            if tag in used_groups
        }
        if group_tag not in groups:
            group_tag = next(iter(groups), None)

        return await self.answer([
            AnswerBody(
                text=self.text.settings_help(
                    types.get(setting_type),
                    groups.get(group_tag),
                    [parameter for parameter in parameters if parameter.group == group_tag],
                ),
                reply_markup=self.IKB.settings_help(types, groups, setting_type, group_tag),
            )
        ])
