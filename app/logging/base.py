import loguru, sys
from functools import partial, wraps
from pathlib import Path
import time
from typing import Literal

from app.logging.paths import LogPaths

LOG_ROTATION_BYTES = 10_000_000


def rotate_by_size(message, file) -> bool:
    # Loguru's built-in size check measures the incoming message in characters.
    file.seek(0, 2)
    size = file.tell()
    return size > 0 and size + len(message.encode('utf-8')) > LOG_ROTATION_BYTES


def retain_logs(directory: Path, stem: str, days: int, archives: list[str]) -> None:
    cutoff = time.time() - days * 86_400
    date = '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    legacy_name = f'{stem}_{date}'
    legacy_patterns = (
        f'{legacy_name}.log',
        f'{legacy_name}.*.log',
        f'{legacy_name}.log.zip',
        f'{legacy_name}.*.log.zip',
    )
    candidates = {Path(archive) for archive in archives}
    for pattern in legacy_patterns:
        candidates.update(directory.glob(pattern))

    for path in candidates:
        try:
            if not path.is_symlink() and path.is_file() and path.stat().st_mtime < cutoff:
                path.unlink(missing_ok=True)
        except FileNotFoundError:
            continue


def at_least(minimum: int):
    return lambda record: record['level'].no >= minimum


def only_levels(*names: str):
    return lambda record: record['level'].name in names


class BotLog:
    def __init__(self, terminal_level: Literal['trace', 'debug', 'info', 'success', 'warning', 'error', 'critical'] = 'debug'):
        self.terminal_level = terminal_level.upper()
        self.loguru = loguru
        self.logger = self.loguru.logger
        self.log_format = """{level.icon}  | <green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <cyan>{message}</cyan> | <blue>[{extra}]</blue>"""
        self.levels = self.create_levels()
        self.sinks = self.handlers()
        self.create_handlers()

    def handlers(self):
        debug_level = self.logger.level('DEBUG').no
        terminal_level = self.logger.level(self.terminal_level).no
        handlers = [
            {
                'sink': sys.stderr,
                'level': self.terminal_level,
                'filter': at_least(terminal_level),
                'format': self.log_format,
                'enqueue': True,
            },
        ]
        handlers.extend(
            self.file_handler(LogPaths.base, name, level, level_filter, days)
            for name, level, level_filter, days in (
                ('bot', 'DEBUG', at_least(debug_level), 7),
                ('message', 'MESSAGE', only_levels('MESSAGE'), 7),
                ('callback', 'CALLBACK', only_levels('CALLBACK'), 7),
                ('warning', 'WARNING', only_levels('WARNING'), 30),
                ('error', 'ERROR', only_levels('ERROR', 'CRITICAL'), 30),
                ('trace', 'TRACE', only_levels('TRACE'), 3),
            )
        )
        return handlers

    def file_handler(self, directory, name, level, level_filter, retention_days):
        directory = Path(directory).resolve()
        # Loguru interprets braces in sink paths as format fields.
        sink = str(directory / f'{name}.log').replace('{', '{{').replace('}', '}}')
        return {
            'sink': sink,
            'level': level,
            'filter': level_filter,
            'format': self.log_format,
            'enqueue': True,
            'catch': True,
            'serialize': True,
            'encoding': 'utf-8',
            'newline': '\n',
            'rotation': rotate_by_size,
            'retention': partial(retain_logs, directory, name, retention_days),
        }

    def create_handlers(self):
        self.logger.remove()
        id_handlers = []
        for handler in self.sinks:
            l = self.logger.add(**handler)
            id_handlers.append(l)
        return self

    def create_levels(self):
        return [
            self.logger.level("MESSAGE", no=15, color="<blue>", icon="💬"),
            self.logger.level("CALLBACK", no=14, color="<blue>", icon="🌐"),
            self.logger.level("BOT START", no=25, color="<white>", icon="🏁"),
            self.logger.level("BOT STOP", no=26, color="<white>", icon="🛑"),
        ]
 
    def decor(self, timer: bool = False, arg: bool = False, logger_kwargs: dict = {}):
        def decorator(func):
            logger = self.logger.bind(**logger_kwargs, module=func.__module__)
            @wraps(func)
            def sync_wrapped(*args, **kwargs):
                start_time = time.perf_counter()
                try:
                    result = func(*args, **kwargs)
                    end_time = time.perf_counter()
                    log_method = logger.debug if timer else logger.trace
                    log_method(f"Функция {func.__name__} выполнена за {end_time - start_time:.4f}")
                    log_method = logger.debug if arg else logger.trace
                    log_method(f"args: {args}, kwargs: {kwargs}")
                    return result
                except Exception as e:
                    logger.warning(e)
                    raise
            return sync_wrapped
        return decorator

    def message(self, msg: str, **kwargs):
        self.logger.log('MESSAGE', f'Text: {msg}', **kwargs)

    def callback(self, callback_data: str | None, *, full_name: str | None = None, **kwargs):
        prefix, _, data = (callback_data or '').partition(':')
        self.logger.log('CALLBACK', f'Prefix: {full_name or prefix}, Data: {data}', **kwargs)
        
    def start(self, **kwargs):
        self.logger.log('BOT START', f'Бот запущен', **kwargs)

    def stop(self, **kwargs):
        self.logger.log('BOT STOP', f'Бот останавливается', **kwargs)

botlog = BotLog()
