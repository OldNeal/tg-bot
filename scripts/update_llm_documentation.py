"""Собрать текст пользовательской документации для промпта ИИ."""
import argparse
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT.parent / 'oldneal-docs' / 'sourse' / 'telegram'
DESTINATION = ROOT / 'docs' / 'llm-bot-guide.md'
SITE_URL = 'https://oldneal.github.io/docs/'


def build_guide(source: Path) -> str:
    pages = sorted(source.rglob('*.md'))
    if not (source / 'index.md').is_file():
        raise FileNotFoundError(f'Не найдена документация Telegram: {source}')

    sections = []
    for page in pages:
        relative = page.relative_to(source)
        if relative.as_posix() == 'version.md':
            continue

        slug = relative.with_suffix('').as_posix()
        url = SITE_URL if slug == 'index' else f'{SITE_URL}{slug}/'
        content = page.read_text(encoding='utf-8')
        content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
        content = re.sub(r'!\[[^\]]*\]\([^\n]*?\)', '', content)
        content = re.sub(r'\n{3,}', '\n\n', content).strip()
        if content:
            sections.append(f'Источник: {url}\n\n{content}')

    return '\n\n---\n\n'.join(sections) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=DEFAULT_SOURCE)
    args = parser.parse_args()
    DESTINATION.write_text(build_guide(args.source), encoding='utf-8')
