from app.redis.base import BaseHashs, BaseStore


class ItemHashs(BaseHashs):
    @staticmethod
    def action(bot_id: int, chat_id: int, prompt_id: int) -> str:
        return f'item:action:{bot_id}:{chat_id}:{prompt_id}'


class ItemStore(BaseStore):
    hashs_cls = ItemHashs
    hashs: type[ItemHashs]

    def lock_action(self, bot_id: int, chat_id: int, prompt_id: int):
        key = self.hashs.action(bot_id, chat_id, prompt_id)
        return self.client.lock(key, timeout=60, blocking=False)
