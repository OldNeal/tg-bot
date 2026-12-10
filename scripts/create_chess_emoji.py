"""Создать набор шахматных эмодзи: python -m scripts.create_chess_emoji."""

import argparse
import asyncio
import os
import re
import struct
from pathlib import Path

from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.exceptions import TelegramAPIError
from aiogram.types import InputSticker
from dotenv import load_dotenv

from scripts.stickers import StickerManager


ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / 'assets' / 'chess' / 'emoji'
PIECES = ('king', 'queen', 'rook', 'bishop', 'knight', 'pawn')
EMOJI = {'king': '👑', 'queen': '👑', 'rook': '🏰', 'bishop': '♟️', 'knight': '🐴', 'pawn': '♟️'}


def files_to_upload() -> list[tuple[Path, str]]:
    files = [
        (ASSET_DIR / f'{color}_{piece}_{background}.png', EMOJI[piece])
        for color in ('white', 'black')
        for background in ('transparent', 'light', 'dark')
        for piece in PIECES
    ]
    files += [(ASSET_DIR / 'empty_light.png', '⬜'), (ASSET_DIR / 'empty_dark.png', '⬛')]
    for path, _ in files:
        if not path.is_file():
            raise ValueError(f'Не найден файл: {path}')
        with path.open('rb') as image:
            header = image.read(24)
        if (len(header) != 24 or header[:8] != b'\x89PNG\r\n\x1a\n'
                or header[12:16] != b'IHDR' or struct.unpack('>II', header[16:24]) != (100, 100)):
            raise ValueError(f'Ожидается PNG размером 100 × 100: {path}')
    return files


async def main() -> None:
    parser = argparse.ArgumentParser(description='Создать набор шахматных эмодзи Telegram')
    parser.add_argument('--name', default='oldneal_chess', help='Начало имени набора; суффикс бота добавляется автоматически')
    parser.add_argument('--title', default='Шахматы Старого Нила', help='Название набора')
    parser.add_argument('--owner', type=int, help='Telegram ID владельца; по умолчанию owner из .env')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', args.name) or '__' in args.name or args.name.endswith('_'):
        raise ValueError('Имя должно начинаться с латинской буквы и содержать только буквы, цифры и одиночные подчёркивания')
    if not 1 <= len(args.title) <= 64:
        raise ValueError('Название набора должно содержать от 1 до 64 символов')

    files = files_to_upload()
    load_dotenv(ROOT / '.env')
    is_dev = os.getenv('is_dev', '').lower() in {'t', 'true', '1'}
    token = (os.getenv('dev_bot_token') or os.getenv('bot_token')) if is_dev else os.getenv('bot_token')
    if not token:
        raise ValueError('В .env не задан токен бота')
    owner = args.owner if args.owner is not None else int(os.getenv('owner') or '0')
    if owner <= 0:
        raise ValueError('Укажите Telegram ID владельца через --owner или owner в .env')

    use_proxy = os.getenv('use_proxy', '').lower() in {'t', 'true', '1'}
    proxy = os.getenv('proxy_url') if use_proxy else None
    if use_proxy and not proxy:
        raise ValueError('Включён прокси, но proxy_url не задан')
    bot = Bot(token=token, session=AiohttpSession(proxy=proxy, timeout=30))
    try:
        me = await bot.get_me()
        if not me.username:
            raise ValueError('У бота отсутствует username')
        name = f'{args.name}_by_{me.username}'
        if len(name) > 64:
            raise ValueError('Имя набора с суффиксом бота превышает 64 символа; сократите --name')
        manager = StickerManager(bot, owner)
        print(f'Загрузка {len(files)} изображений для набора {name}...', flush=True)
        stickers = []
        for index, (path, emoji) in enumerate(files, 1):
            uploaded = await manager.upload(path)
            stickers.append(InputSticker(sticker=uploaded.file_id, format='static', emoji_list=[emoji]))
            print(f'[{index}/{len(files)}] {path.name}', flush=True)
        await manager.create_set(name, args.title, stickers, sticker_type='custom_emoji')
        print(f'Готово: https://t.me/addemoji/{name}')
    finally:
        await bot.session.close()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (ValueError, TelegramAPIError, OSError, asyncio.TimeoutError) as error:
        print(f'Не удалось создать набор: {type(error).__name__}: {error}')
        raise SystemExit(1) from None
