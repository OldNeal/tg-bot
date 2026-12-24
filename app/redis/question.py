import json

from app.redis.base import BaseStore, BaseHashs


class QuestionHashs(BaseHashs):
    MODERATION = '{namespace}:{chat_id}:{author_tg_id}:{message_id}'
    QUIZ_ACTIVE = 'quiz_active:{tg_id}:{question_id}'
    QUIZ_RESULT = 'quiz_result:{tg_id}:{message_id}'
    REPORT_MUTE = 'question_report_mute:{user_id}'
    AUTO_CREATE_BLOCKED = 'question_auto_create_blocked:{tg_id}'

    @classmethod
    def moderation(cls, namespace: str, chat_id: int, author_tg_id: int, message_id: int | None = None):
        key = f'{namespace}:{chat_id}:{author_tg_id}'
        return f'{key}:{message_id}' if message_id is not None else key

    @classmethod
    def quiz_active(cls, tg_id: int, question_id: int):
        return cls.QUIZ_ACTIVE.format(tg_id=tg_id, question_id=question_id)


class QuestionStore(BaseStore):
    hashs_cls = QuestionHashs
    hashs: type[QuestionHashs]

    async def auto_create_blocked(self, tg_id: int) -> bool:
        return bool(await self.client.exists(self.hashs.AUTO_CREATE_BLOCKED.format(tg_id=tg_id)))

    async def set_auto_create_blocked(self, tg_id: int, blocked: bool):
        key = self.hashs.AUTO_CREATE_BLOCKED.format(tg_id=tg_id)
        if blocked:
            await self.client.set(key, '1')
        else:
            await self.client.delete(key)

    async def pending_moderation(
        self, chat_id: int, namespaces: tuple[str, ...], *, author_tg_id: int | None = None,
    ):
        payloads = []
        for namespace in namespaces:
            prefix = f'{namespace}:{chat_id}:{author_tg_id if author_tg_id is not None else "*"}'
            keys = [key async for key in self.client.scan_iter(match=f'{prefix}:*')]
            if author_tg_id is not None and namespace == namespaces[0]:
                keys.append(prefix)
            for key in dict.fromkeys(keys):
                payload_text = await self.client.get(key)
                if not payload_text:
                    continue
                try:
                    payload = json.loads(payload_text)
                    if author_tg_id is not None:
                        if int(payload['author_tg_id']) != author_tg_id:
                            continue
                        if key == prefix:
                            current_key = self.hashs.moderation(
                                namespace, chat_id, author_tg_id, int(payload['moderation_message_id']),
                            )
                            if await self.client.exists(current_key):
                                continue
                    if payload.get('status', 'pending') == 'pending' and (payload.get('question') if payload.get('operation') == 'report' else payload['request']['question']):
                        payloads.append(payload)
                except (AttributeError, KeyError, TypeError, ValueError):
                    continue
        return sorted(payloads, key=lambda item: int(item.get('moderation_message_id', 0)))

    async def approved_reports(self, namespace: str, chat_id: int):
        payloads = []
        async for key in self.client.scan_iter(match=f'{namespace}:{chat_id}:*:*'):
            raw = await self.client.get(key)
            if not raw:
                continue
            try:
                payload = json.loads(raw)
                if payload.get('operation') == 'report' and payload.get('status') == 'approved':
                    int(payload['question_id'])
                    int(payload['moderation_message_id'])
                    payloads.append(payload)
            except (AttributeError, KeyError, TypeError, ValueError):
                continue
        return sorted(payloads, key=lambda item: int(item['moderation_message_id']), reverse=True)

    async def get_moderation(self, chat_id: int, author_tg_id: int, message_id: int, namespaces: tuple[str, ...]):
        for namespace in namespaces:
            payload = await self.client.get(self.hashs.moderation(namespace, chat_id, author_tg_id, message_id))
            if payload is not None:
                return payload
        # Legacy creation requests were stored without their moderation message id.
        if namespaces:
            return await self.client.get(self.hashs.moderation(namespaces[0], chat_id, author_tg_id))
        return None

    async def replace_pending_moderation(self, namespace: str, chat_id: int, old_payload: dict, new_payload: dict):
        author = int(old_payload['author_tg_id'])
        old_key = self.hashs.moderation(namespace, chat_id, author, int(old_payload['moderation_message_id']))
        new_key = self.hashs.moderation(namespace, chat_id, author, int(new_payload['moderation_message_id']))
        async with self.client.pipeline(transaction=True) as transaction:
            transaction.set(old_key, json.dumps(old_payload, ensure_ascii=False))
            transaction.set(new_key, json.dumps(new_payload, ensure_ascii=False))
            await transaction.execute()

    async def get_report_mute(self, user_id: int):
        raw = await self.client.get(self.hashs.REPORT_MUTE.format(user_id=user_id))
        return json.loads(raw) if raw else None

    async def save_report_restriction(self, namespace: str, chat_id: int, payload: dict, user_id: int, duration: int):
        mute_key = self.hashs.REPORT_MUTE.format(user_id=user_id)
        moderation_key = self.hashs.moderation(namespace, chat_id, int(payload['author_tg_id']), int(payload['moderation_message_id']))
        async with self.client.pipeline(transaction=True) as transaction:
            if duration:
                transaction.set(mute_key, json.dumps(payload['report_restriction'], ensure_ascii=False), ex=duration)
            else:
                transaction.delete(mute_key)
            transaction.set(moderation_key, json.dumps(payload, ensure_ascii=False))
            await transaction.execute()

    async def get_anonymous_report(self, namespace: str, chat_id: int, message_id: int):
        pattern = self.hashs.moderation(namespace, chat_id, '*', message_id)
        async for key in self.client.scan_iter(match=pattern):
            raw = await self.client.get(key)
            if raw is not None:
                payload = json.loads(raw)
                if payload.get('operation') == 'report' and payload.get('is_anonim', False):
                    return raw
        return None

    async def save_moderation(self, namespace: str, chat_id: int, payload: dict, ttl: int | None = None):
        key = self.hashs.moderation(
            namespace,
            chat_id,
            int(payload['author_tg_id']),
            int(payload['moderation_message_id']),
        )
        return await self.client.set(key, json.dumps(payload, ensure_ascii=False))

    async def save_report_moderation(self, namespace: str, chat_id: int, payload: dict, result_id: int):
        author = int(payload['author_tg_id'])
        moderation_key = self.hashs.moderation(namespace, chat_id, author, int(payload['moderation_message_id']))
        result_key = self.hashs.QUIZ_RESULT.format(tg_id=author, message_id=result_id)
        async with self.client.pipeline(transaction=True) as transaction:
            transaction.set(moderation_key, json.dumps(payload, ensure_ascii=False))
            transaction.delete(result_key)
            await transaction.execute()

    async def save_quiz_result(self, tg_id: int, message_id: int, payload: dict, ttl: int):
        key = self.hashs.QUIZ_RESULT.format(tg_id=tg_id, message_id=message_id)
        await self.client.set(key, json.dumps(payload, ensure_ascii=False), ex=ttl)

    async def get_quiz_result(self, tg_id: int, message_id: int):
        key = self.hashs.QUIZ_RESULT.format(tg_id=tg_id, message_id=message_id)
        raw = await self.client.get(key)
        return json.loads(raw) if raw else None

    async def delete_quiz_result(self, tg_id: int, message_id: int):
        key = self.hashs.QUIZ_RESULT.format(tg_id=tg_id, message_id=message_id)
        await self.client.delete(key)

    async def delete_active_quiz(self, tg_id: int, question_id: int):
        return await self.client.delete(self.hashs.quiz_active(tg_id, question_id))
