"""Метаданные команд, общие для обработчиков, меню и справки."""
import json
from pathlib import Path


with Path(__file__).with_suffix('.json').open(encoding='utf-8') as metadata_file:
    COMMAND_METADATA = json.load(metadata_file)


def menu_commands(scope: str) -> dict[str, str]:
    """Вернуть команды одного раздела меню в порядке реестра."""
    return {
        name: metadata['menu_description']
        for name, metadata in COMMAND_METADATA.items()
        if metadata.get('scope') == scope
    }
