from app.tg.callback.base import BaseCall


class LLMChatStartCall(BaseCall, prefix='aics1', full_name='ai_chat_start'):
    pass


class LLMChatLimitCall(BaseCall, prefix='aicl', full_name='ai_chat_limit'):
    pass


class LLMChatStopCall(BaseCall, prefix='aics', full_name='ai_chat_stop'):
    pass
