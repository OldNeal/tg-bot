from typing import ClassVar, Self

from aiogram.filters.callback_data import CallbackData

class BaseCall(CallbackData, prefix='base'):
    tg_id: int
    is_check: bool = True

    _full_name: ClassVar[str] = 'base'
    _legacy_prefix: ClassVar[str | None] = None

    def __init_subclass__(
        cls, *, prefix: str, full_name: str | None = None,
        legacy_prefix: str | None = None, **kwargs,
    ) -> None:
        super().__init_subclass__(prefix=prefix, **kwargs)
        cls._full_name = full_name if full_name is not None else prefix
        cls._legacy_prefix = legacy_prefix

    @property
    def full_name(self) -> str:
        return self._full_name

    @classmethod
    def unpack(cls, value: str) -> Self:
        prefix, separator, payload = value.partition(cls.__separator__)
        if prefix in (cls._full_name, cls._legacy_prefix):
            value = f'{cls.__prefix__}{separator}{payload}'
        return super().unpack(value)

class MenuCall(BaseCall, prefix='menu', full_name='menu'):
    where: str
    
class BackCall(BaseCall, prefix='back', full_name='back'):
    where: str

class PageCall(BaseCall, prefix='page', full_name='page'):
    page: int

class SearchPageCall(PageCall, prefix='search_page'):
    search_ref: str

class ContextPageCall(PageCall, prefix='context_page'):
    context_ref: str

class CancelCall(BaseCall, prefix='can', full_name='cancel'):
    pass

class MessageDeleteCall(BaseCall, prefix='md', full_name='message_delete'):
    text: str | None = None

class AccertCancelCall(BaseCall, prefix='ac', full_name='accert_cancel'):
    accert: bool = False
    cancel: bool = False
