"""Работа с наборами стикеров и кастомных эмодзи Telegram."""

from pathlib import Path
from typing import Literal

from aiogram import Bot
from aiogram.types import FSInputFile, File, InputSticker, StickerSet

StickerFormat = Literal['static', 'animated', 'video']
StickerType = Literal['regular', 'mask', 'custom_emoji']


class StickerManager:
    """Выполняет операции от имени переданного бота для владельца набора."""

    def __init__(self, bot: Bot, user_id: int):
        self.bot = bot
        self.user_id = user_id

    @staticmethod
    def sticker(
        path: str | Path,
        emoji_list: list[str],
        *,
        sticker_format: StickerFormat = 'static',
        keywords: list[str] | None = None,
    ) -> InputSticker:
        """Подготовить локальный файл к добавлению в набор."""
        return InputSticker(
            sticker=FSInputFile(path),
            format=sticker_format,
            emoji_list=emoji_list,
            keywords=keywords,
        )

    async def upload(self, path: str | Path, *, sticker_format: StickerFormat = 'static') -> File:
        return await self.bot.upload_sticker_file(
            user_id=self.user_id,
            sticker=FSInputFile(path),
            sticker_format=sticker_format,
        )

    async def create_set(
        self,
        name: str,
        title: str,
        stickers: list[InputSticker],
        *,
        sticker_type: StickerType = 'regular',
        needs_repainting: bool = False,
    ) -> bool:
        return await self.bot.create_new_sticker_set(
            user_id=self.user_id,
            name=name,
            title=title,
            stickers=stickers,
            sticker_type=sticker_type,
            needs_repainting=needs_repainting,
        )

    async def add(self, name: str, sticker: InputSticker) -> bool:
        return await self.bot.add_sticker_to_set(user_id=self.user_id, name=name, sticker=sticker)

    async def get_set(self, name: str) -> StickerSet:
        return await self.bot.get_sticker_set(name=name)

    async def delete_sticker(self, sticker_file_id: str) -> bool:
        return await self.bot.delete_sticker_from_set(sticker=sticker_file_id)
