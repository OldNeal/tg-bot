"""Вызовы Core для диалога с ИИ."""
from app.logic.base import BaseLogic
from app.logic.llm_prompts import command_context
from app.logic.utils import class_decor


@class_decor
class LLMChatLogic(BaseLogic):
    async def limit(self):
        return await self.client.llm_limit_llm_limit_get()

    async def complete(self, question: str):
        query = self.schemas.QueryLLMAsk(prompt=question, system=command_context(free_chat=True), max_tokens=1500)
        return await self.client.llm_ask_llm_ask_post(query)
