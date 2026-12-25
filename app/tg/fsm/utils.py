from hashlib import sha256
from json import dumps

from aiogram.enums import ChatType
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

class FSMUtils:
    prefixs: list[str] = []

    def __init__(self, state: FSMContext | None, prefix_two: str = ''):
        self._state = state
        self.prefix_two = prefix_two

    @property
    def state(self):
        return self._state

    def add_prefix(self, *prefix_two: str):
        return FSMUtils(self._state, (self.prefix + '_'.join(prefix_two)).removeprefix('_').removesuffix('_'))

    @property
    def prefix(self):
        return '_'.join(self.prefixs + [self.prefix_two])

    async def get_value(self, key: str, default = None):
        return await self._state.get_value(self.prefix + key, default)

    async def update_data(self, **kwargs):
        state_keys = await self.get_value('state_keys', [])
        return await self._state.update_data(**{self.prefix + k: v for k, v in kwargs.items()} | {self.prefix + 'state_keys': state_keys + [self.prefix + k for k in kwargs.keys() if self.prefix + k not in state_keys]})

    async def _remember_reference(self, key: str, value, serialized: str) -> str:
        ref = sha256(serialized.encode('utf-8')).hexdigest()[:16]
        values = await self.get_value(key, {})
        values.pop(ref, None)
        values[ref] = value
        await self.update_data(**{key: dict(list(values.items())[-20:])})
        return ref

    async def _recall_reference(self, key: str, ref: str):
        values = await self.get_value(key, {})
        return values.get(ref)

    async def remember_search(self, value: str) -> str:
        return await self._remember_reference('search_values', value, value)

    async def recall_search(self, ref: str) -> str | None:
        return await self._recall_reference('search_values', ref)

    async def remember_navigation(self, **context) -> str:
        return await self._remember_reference('navigation_contexts', context, dumps(context, sort_keys=True))

    async def recall_navigation(self, ref: str) -> dict | None:
        return await self._recall_reference('navigation_contexts', ref)

    async def set_state(self, new_state = None):
        return await self._state.set_state(new_state)

    async def get_state(self):
        return await self._state.get_state()

    async def get_data(self):
        data = await self._state.get_data()
        return {k.replace(self.prefix, ''):v for k,v in data.items()}

    async def clear(self):
        return await self._state.clear()

    async def clear_this_state(self):
        data = await self._state.get_data()
        for key in data.get(self.prefix + 'state_keys', []):
            data.pop(key, None)
        data.pop(self.prefix + 'state_keys', None)
        return await self._state.set_data(data)

    async def set_data(self, data: dict):
        return await self._state.set_data({self.prefix + k: v for k, v in data.items() if not v is None})

    async def remove_value(self, key: str):
        data = await self._state.get_data()
        full_key = self.prefix + key
        data.pop(full_key, None)
        state_keys_key = self.prefix + 'state_keys'
        if state_keys_key in data:
            data[state_keys_key] = [
                saved_key for saved_key in data[state_keys_key] if saved_key != full_key
            ]
        return await self._state.set_data(data)

    async def save_message(self, chat_id: int, message_id: int):
        return await self.update_data(chat_id=chat_id, message_id=message_id)

    async def get_message(self) -> tuple[int, int]:
        return await self.get_value('chat_id'), await self.get_value('message_id')

    async def is_prompt_reply(self, message: Message) -> bool:
        chat_id, prompt_id = await self.get_message()
        return chat_id == message.chat.id and prompt_id is not None and (
            message.chat.type == ChatType.PRIVATE
            or (message.reply_to_message is not None and message.reply_to_message.message_id == prompt_id)
        )

    async def remove_message(self):
        await self.remove_value('chat_id')
        await self.remove_value('message_id')

    async def pop_value(self, key: str, default = None):
        data = await self._state.get_data()
        if self.prefix + key in data:
            value = data.pop(self.prefix + key, default)
            state_keys = data.get('state_keys', [])
            data['state_keys'] = [k for k in state_keys if key not in k]
        else:
            value = default
        await self._state.set_data(data)
        return value

class MainFSM(FSMUtils):
    prefixs = ['main']

class HelpFSM(FSMUtils):
    prefixs = ['help_ai']

class LLMChatFSM(FSMUtils):
    prefixs = ['ai_chat']

class BeyonderFSM(FSMUtils):
    prefixs = ['beyonder']

class HistoryEditFSM(FSMUtils):
    prefixs = ['history_edit']

    async def migrate_legacy(self):
        from app.tg.fsm.state import BeyonderState

        if await self.get_state() not in (BeyonderState.history_input.state, BeyonderState.history_confirm.state):
            return
        data = await self._state.get_data()
        legacy = BeyonderFSM(self._state)
        if legacy.prefix + 'history_values' not in data:
            return
        keys = ('history_values', 'history_field', 'chat_id', 'message_id')
        values = {key: data[legacy.prefix + key] for key in keys if legacy.prefix + key in data}
        if await self.get_value('history_values') is None:
            await self.update_data(**values)
        for key in keys:
            await legacy.remove_value(key)

class WikiFSM(FSMUtils):
    prefixs = ['wiki']

class OrganFSM(FSMUtils):
    prefixs = ['organ']

class OrganFeaturesFSM(FSMUtils):
    prefixs = ['organ_features']

class StatsFSM(FSMUtils):
    prefixs = ['stats']

class NewsPaperFSM(FSMUtils):
    prefixs = ['news_paper']

class QuestionFSM(FSMUtils):
    prefixs = ['question']

class ItemFSM(FSMUtils):
    prefixs = ['item']


class ShopFSM(FSMUtils):
    prefixs = ['shop']


class PromoCodeFSM(FSMUtils):
    prefixs = ['promocode']


class ChatFSM(FSMUtils):
    prefixs = ['chat_settings']


class AccountLinkFSM(FSMUtils):
    prefixs = ['account_link']


class BuffAdminFSM(FSMUtils):
    prefixs = ['buff_admin']
