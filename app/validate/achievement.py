from dataclasses import dataclass
from enum import StrEnum
import hashlib

from app.core.schemas import AchievementProgress


def achievement_code_token(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()[:16]


class AchievementOrigin(StrEnum):
    # Keep the old from_info values in callbacks that have already been sent.
    COMMAND = '0'
    INFO = '1'
    MENU = 'm'


class AchievementTemplate(StrEnum):
    PATH = 'world_first_zero'
    ANCIENT = 'world_first_ga'

    @classmethod
    def from_code(cls, code: str) -> 'AchievementTemplate | None':
        prefix, _, suffix = code.rpartition('_')
        return next((template for template in cls if template == prefix and suffix.isdecimal()), None)

    @property
    def title(self) -> str:
        return 'Первые боги путей' if self == self.PATH else 'Первые Великие Древние'

    @property
    def emoji(self) -> str:
        return '🌟' if self == self.PATH else '🌌'


@dataclass(frozen=True)
class AchievementSeries:
    levels: tuple[AchievementProgress, ...]
    template: AchievementTemplate | None = None

    @property
    def has_earned_level(self) -> bool:
        return any(level.earned_at is not None for level in self.levels)

    @property
    def progress_percent(self) -> float:
        if self.template:
            return 100 * sum(level.earned_at is not None for level in self.levels) / len(self.levels)
        target = next((level for level in self.levels if level.earned_at is None), None)
        if target is None or target.threshold <= 0:
            return 100
        current = min(max(target.current_value, 0), target.threshold)
        return 100 * current / target.threshold

    @property
    def name(self) -> str:
        if self.template:
            return self.template.title
        name = self.levels[0].name
        title, _, suffix = name.rpartition(' ')
        return title if len(self.levels) > 1 and suffix.isdecimal() else name
