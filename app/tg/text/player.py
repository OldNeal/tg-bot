from html import escape

from app.core.schemas import PlayerCard
from app.tg.text.base import BaseText


class PlayerText(BaseText):
    @classmethod
    def card(cls, data: PlayerCard):
        chess = data.games.chess
        lines = [
            f'<b>🎮 Карточка игрока · {escape(data.name)}</b>',
            f'🆔 ID игрока: {data.player_id if data.player_id is not None else "—"}',
            '',
            '<b>♟️ Шахматы</b>',
            f'Начато партий: {chess.games_started}',
            f'Завершено партий: {chess.games_finished}',
            f'Активных партий: {chess.active}',
            f'Матовых партий: {chess.checkmates}',
            f'Ничьих: {chess.draws}',
            f'Партий со сдачей: {chess.resignations}',
            f'Ходов: {chess.moves}',
            '',
            f'📯 Рейтинг викторины: {data.games.erudite.value:.1f}' if data.games.erudite else '📯 Рейтинг викторины: —',
        ]
        return '\n'.join(lines)
