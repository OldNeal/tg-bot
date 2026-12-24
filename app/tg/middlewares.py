import uuid
from typing import Callable, Dict, Any, Awaitable
from datetime import datetime
from time import time
from aiogram import BaseMiddleware
from aiogram.enums import ChatType
from aiogram.types import Chat, Message, CallbackQuery, User, Update
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.dispatcher.flags import get_flag
from redis.exceptions import RedisError
from httpx2 import HTTPError
from telegram_click_aio.parser import (
    is_argument_key,
    parse_command_args,
    remove_naming_prefix,
    split_into_tokens,
)

from config import settings
from app.logging.base import botlog
from app.tg.text.utils import TextHTML
from app.tg.callback.base import BaseCall
from app.tg.args import to_json, is_admin, is_reply
from app.exception.base import (
    CoreError,
    CoreTimeoutError,
    BotError,
    PythonError,
    ALienCallbackError,
    ButtonUnavailableError,
    CommandUnavailableError
)
from app.exception.question import QuestionPrivateChatError
from app.logic.base import BaseLogic, request_headers, resolve_user_id
from app.redis.store import store
from app.service.base import BaseService
from app.validate.tg import Answer

class GroupMessageInteractionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any],
    ) -> Any:
        message = event.message if isinstance(event, CallbackQuery) else event.reply_to_message
        if isinstance(message, Message) and message.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
            ephemeral_id = message.ephemeral_message_id
            receiver = event.from_user
            if ephemeral_id is None or receiver is not None:
                try:
                    await store.group_message.refresh(
                        data['bot'].id,
                        message.chat.id,
                        message.message_id if ephemeral_id is None else ephemeral_id,
                        time(),
                        settings.telegram_group_message_ttl,
                        receiver.id if ephemeral_id is not None else None,
                    )
                except RedisError:
                    botlog.logger.exception(
                        'Не удалось продлить срок удаления сообщения',
                        chat_id=message.chat.id,
                        message_id=message.message_id,
                    )
        return await handler(event, data)


class UserUpdateMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any],
    ) -> Any:
        is_user_update = get_flag(data, 'is_user_update', default=True)
        if is_user_update:
            user: User | None = data.get('event_from_user')
            chat: Chat | None = data.get('event_chat')
            is_manual_update = (
                isinstance(event, Message)
                and bool(event.text)
                and event.text.split(maxsplit=1)[0].split('@', 1)[0] == '/update'
            )
            if user is not None and chat is not None and not user.is_bot and not is_manual_update:
                lock_token = uuid.uuid4().hex

                if not await store.user.is_user_updated(user.id):
                    locked = await store.user.acquire_user_update_lock(user.id, lock_token)
                    if locked:
                        try:
                            if not await store.user.is_user_updated(user.id):
                                request_id = data.get('request_id')
                                user_id = await resolve_user_id(
                                    user.id, user=user, headers=request_headers(request_id),
                                )
                                data['user_id'] = user_id
                                logic = BaseLogic(
                                    user=user,
                                    chat=chat,
                                    user_id=user_id,
                                    request_id=request_id,
                                )
                                await logic.update_user()
                                await store.user.mark_user_updated(user.id)
                        except (CoreError, CoreTimeoutError) as error:
                            botlog.logger.warning(
                                'Не удалось обновить профиль пользователя',
                                tg_id=user.id,
                                error=str(error),
                            )
                        finally:
                            await store.user.release_user_update_lock(user.id, lock_token)
        return await handler(event, data)


class BotLogMessageMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        is_logging = get_flag(data, 'is_logging', default=True)
        msg = event
        request_id = uuid.uuid4().hex
        with botlog.logger.contextualize(tg_id=msg.from_user.id, chat_id=msg.chat.id, request_id=request_id):
            if is_logging:
                botlog.message(msg.text)
            with botlog.logger.catch(reraise=True):
                data['request_id'] = request_id
                result = await handler(event, data)
                return result

class BotLogCallbackQueryMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        is_logging = get_flag(data, 'is_logging', default=True)
        callback = event
        request_id = uuid.uuid4().hex
        with botlog.logger.contextualize(tg_id=callback.from_user.id, chat_id=callback.message.chat.id if callback.message else None, callback_id=event.id, request_id=request_id):
            if is_logging:
                callback_data = data.get('callback_data')
                full_name = callback_data.full_name if isinstance(callback_data, BaseCall) else None
                botlog.callback(callback.data, full_name=full_name)
            with botlog.logger.catch(reraise=True):
                data['request_id'] = request_id
                result = await handler(event, data)
                return result



class ExceptionMessageMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        async def answer(text: str) -> Message:
            [message] = await BaseService.text_broadcast([
                Answer(
                    chat_tg_id=event.chat.id,
                    message_thread_id=event.message_thread_id if event.is_topic_message else None,
                    text=text,
                ),
            ], bot=data['bot'])
            return message

        is_send_dowload_sticker = get_flag(data, 'is_send_dowload_sticker', default=True)
        is_send_exception = get_flag(data, 'is_send_exception', default=True)
        is_message_delete = True
        if is_send_dowload_sticker:
            download = await data['bot'].send_message(
                chat_id=event.chat.id,
                message_thread_id=event.message_thread_id if event.is_topic_message else None,
                text='⏳',
            )
        try:
            result = await handler(event, data)
            return result
        except BotError as bote:
            is_message_delete = bote.is_delete_user_message
            botlog.logger.trace(f'AioPartPath: {bote}', tg_id=event.from_user.id, chat_id=event.chat.id)
            if is_send_exception:
                await answer((TextHTML(bote.to_msg).escape())[:4000])
        except (TelegramBadRequest, TelegramForbiddenError) as e:
            botlog.logger.warning(f'AioPartPath: {e}', tg_id=event.from_user.id, chat_id=event.chat.id)
        except HTTPError:
            botlog.logger.exception('Ошибка HTTP в боте', tg_id=event.from_user.id, chat_id=event.chat.id)
            if is_send_exception:
                await answer('⚠️ Ошибка сети при работе бота')
        except Exception as e:
            str_e = str(e)
            botlog.logger.error(f'AioPartPath: {e}', tg_id=event.from_user.id, chat_id=event.chat.id)
            if is_send_exception:
                if event.from_user.id == settings.owner:
                    await answer(f'{PythonError.msg}: {(TextHTML(str_e).escape())[:4000]}')
                else:
                    await answer(f'{PythonError.msg}')
            raise e
        finally:
            if is_send_dowload_sticker:
                try:
                    await download.delete()
                except TelegramBadRequest as error:
                    if 'message to delete not found' not in error.message.lower():
                        raise
            try:
                is_message_delete = get_flag(data, 'is_message_delete', default=is_message_delete)
                if is_message_delete:
                    await event.delete()
            except Exception:
                pass

class ExceptionCallbackQueryMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        is_send_exception = get_flag(data, 'is_send_exception', default=True)
        callback_data: BaseCall = data.get('callback_data')
        check_is_user = True
        answer_text = ''
        chat_id = event.message.chat.id if event.message else None
        try:
            if check_is_user and callback_data.is_check:
                if event.from_user.id != callback_data.tg_id:
                    raise ALienCallbackError('This user enter is alien event keyboard', tg_id=event.from_user.id, chat_id=chat_id)
            result = await handler(event, data)
            return result, event
        except BotError as bote:
            botlog.logger.trace(f'AioPartPath: {bote}', tg_id=event.from_user.id, chat_id=chat_id)
            if is_send_exception:
                await event.answer(f'{TextHTML(bote.to_msg).escape()[:200]}', show_alert=True)
        except (TelegramBadRequest, TelegramForbiddenError) as e:
            botlog.logger.warning(f'AioPartPath: {e}', tg_id=event.from_user.id, chat_id=chat_id)
        except HTTPError:
            botlog.logger.exception('Ошибка HTTP в боте', tg_id=event.from_user.id, chat_id=chat_id)
            if is_send_exception:
                await event.answer('⚠️ Ошибка сети при работе бота', show_alert=True)
        except Exception as e:
            str_e = str(e)
            botlog.logger.error(f'AioPartPath: {e}', tg_id=event.from_user.id, chat_id=chat_id)
            if is_send_exception:
                if event.from_user.id == settings.owner:
                    answer_text = f'{PythonError.msg}: {str_e[:200]}'
                else:
                    answer_text = f'{PythonError.msg}'
                await event.answer(answer_text, show_alert=True)
            raise e

class ServiceMiddleware(BaseMiddleware):
    def __init__(self, service: type[BaseService]):
        super().__init__()
        self.service = service

    async def __call__(
        self,
        handler: Callable[[Update, Dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        message: Message | None = data.get('event_update').message
        kwargs = {'request_id':data.get('request_id')}
        if message:
            try:
                service_args = [to_json, is_admin, is_reply]
                service_names = {
                    name
                    for argument in service_args
                    for name in argument.names
                }
                short_service_names = {
                    name
                    for argument in service_args
                    for name in argument.names
                    if len(name) == 1
                }
                service_tokens = []
                for token in split_into_tokens(message.text or ''):
                    if not is_argument_key(token):
                        continue
                    name = remove_naming_prefix(token).split('=', 1)[0]
                    if name in service_names or (
                        len(name) > 1
                        and all(char in short_service_names for char in name)
                    ):
                        service_tokens.append(token)
                kwargs |= parse_command_args(' '.join(service_tokens), service_args)
            except Exception as e:
                botlog.logger.trace(e)
        user = data['event_from_user']
        user_id = data.get('user_id')
        if user_id is None:
            user_id = await resolve_user_id(
                user.id, user=user, headers=request_headers(kwargs['request_id']),
            )
            data['user_id'] = user_id
        data['service'] = self.service(
            user=user,
            user_id=user_id,
            chat=data.get('event_chat'),
            message=data.get('event_update').message,
            callback=data.get('event_update').callback_query,
            state=data.get('state'),
            **kwargs
            )
        return await handler(event, data)

class PrivateChatMiddleware(BaseMiddleware):
    def __init__(self, exception=QuestionPrivateChatError):
        super().__init__()
        self.exception = exception

    async def __call__(
        self,
        handler: Callable[[Update, Dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        service: BaseService = data.get('service')
        try:
            return await handler(event, data)
        except self.exception:
            await service.go_private_chat()

class ButtonUnavailableMiddleware(BaseMiddleware):
    exception = ButtonUnavailableError

    def __init__(self, *, is_unavailable: bool = False):
        super().__init__()
        self.is_unavailable = is_unavailable

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        is_unavailable = get_flag(data, 'is_unavailable', default=self.is_unavailable)
        if is_unavailable:
            raise self.exception()
        return await handler(event, data)

class CommandUnavailableMiddleware(ButtonUnavailableMiddleware):
    exception = CommandUnavailableError
