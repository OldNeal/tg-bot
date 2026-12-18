from html import escape

from app.core.schemas import ChessStoredBoard
from app.tg.text.base import BaseText
from app.validate.minigame import MiniGameRound


class MiniGameText(BaseText):
    choices = {'rock': '🪨 Камень', 'paper': '📄 Бумага', 'scissors': '✂️ Ножницы'}
    results = {'win': '🎉 Вы победили!', 'draw': '🤝 Ничья!', 'lose': '🤖 Победил бот.'}

    @classmethod
    def invitation(cls) -> str:
        return '🎮 Камень, ножницы, бумага! Выберите ход:'

    @classmethod
    def round_result(cls, game: MiniGameRound) -> str:
        return '\n'.join((
            f"Ваш ход: {cls.choices[game.player_choice]}",
            f"Ход бота: {cls.choices[game.bot_choice]}",
            cls.results[game.result],
            '',
            'Сыграем ещё раз?',
        ))

    @staticmethod
    def _name(player) -> str:
        return escape(player.name) if player else '—'

    @classmethod
    def chess_lobby(cls, board: ChessStoredBoard) -> str:
        header = f'<b>♟️ Шахматный вызов · №{board.game_id}</b>'
        owner = cls._name(board.owner)
        opponent = cls._name(board.opponent)
        players = f'👤 {owner}  ⚔️  {opponent}' if board.opponent else f'👤 {owner} ищет соперника'
        if board.status == 'cancelled':
            return f'{header}\n\n{players}\n\n❌ Вызов отменён'
        if board.status == 'declined':
            return f'{header}\n\n{players}\n\n❌ Вызов отклонён'
        status = '🎨 Выберите цвет фигур или доверьтесь жребию'
        if board.status == 'pending':
            if board.opponent:
                status = '⏳ Ожидается ответ соперника. Вы можете выбрать цвет фигур'
            else:
                status = '⏳ Вызов может принять любой игрок. Цвет фигур можно выбрать после принятия вызова'
                return f'{header}\n\n{players}\n\n{status}'
        colors = {'white': 'белые', 'black': 'чёрные', 'random': 'жребий', None: 'ещё не выбран'}
        choices = f'{owner} · {colors[board.owner_color]}'
        if board.opponent:
            choices += f'\n{opponent} · {colors[board.opponent_color]}'
        return f'{header}\n\n{players}\n\n{status}\n<blockquote>{choices}</blockquote>'

    @classmethod
    def chess_board(cls, board: ChessStoredBoard) -> str:
        def pieces_text(pieces):
            return ' '.join(
                cls.html('♟️').custom_emoji(ChessEmodzi.TRANSPARENT[piece]) for piece in pieces
            ) or '—'

        header = f'<b>♟️ Шахматы · партия №{board.game_id}</b>'
        if board.opponent:
            white, black = (board.owner, board.opponent) if board.owner_is_white else (board.opponent, board.owner)
            header += f'\n\n⚪️ Белые · {cls._name(white)}\n⚫️ Чёрные · {cls._name(black)}'
        else:
            header += f'\n\n👤 {cls._name(board.owner)} играет за обе стороны'

        captures = (f'<blockquote>⚪️ Белые взяли: {pieces_text(board.captured_by_white)}\n'
                    f'⚫️ Чёрные взяли: {pieces_text(board.captured_by_black)}</blockquote>')
        if board.finished:
            result = 'Ничья.' if board.winner is None else ('Победили белые.' if board.winner else 'Победили чёрные.')
            if board.is_checkmate:
                result = f'Мат. {result}'
            elif board.result == 'resignation':
                result = f'{"Чёрные" if board.winner else "Белые"} сдались. {result}'
            return f'{header}\n\n🏁 <b>{result}</b>\n\n{captures}'

        turn = '⚪️ Ход белых' if board.white_turn else '⚫️ Ход чёрных'
        check = '\n⚠️ <b>Шах!</b>' if board.is_check else ''
        prompt = (f'Выбрана клетка <code>{escape(board.selected)}</code> · доступные ходы отмечены зелёным'
                  if board.selected else 'Выберите фигуру на доске')
        return f'{header}\n\n<b>{turn}</b>{check}\n{prompt}\n\n{captures}'


class ChessEmodzi:
    SYMBOLS = {
        'p': '♟', 'n': '♞', 'b': '♝', 'r': '♜', 'q': '♛', 'k': '♚',
        'P': '♙', 'N': '♘', 'B': '♗', 'R': '♖', 'Q': '♕', 'K': '♔',
    }
    TRANSPARENT = {
        'K': '5246737945783742849', 'Q': '5246876527198512504',
        'R': '5249449478896790694', 'B': '5249265980714036635',
        'N': '5249401160514711166', 'P': '5248966415335075086',
        'k': '5249132016389107195', 'q': '5249200048671075893',
        'r': '5249358584503903996', 'b': '5247157035807582966',
        'n': '5249277547060965090', 'p': '5247122615939674077',
    }
    # Ключ: символ фигуры python-chess и цвет клетки (0 — тёмная).
    PIECES = {
        ('K', 1): '5249183921068879389', ('Q', 1): '5247180353185030222',
        ('R', 1): '5249395602827028293', ('B', 1): '5246717016408108082',
        ('N', 1): '5249425942476007423', ('P', 1): '5249099443357133805',
        ('K', 0): '5249162059685342910', ('Q', 0): '5247030845373458557',
        ('R', 0): '5249384148149251722', ('B', 0): '5247039297869097350',
        ('N', 0): '5248987293171102936', ('P', 0): '5249476185003437284',
        ('k', 1): '5246968856110476634', ('q', 1): '5246867915789085373',
        ('r', 1): '5249379513879536919', ('b', 1): '5249430563860817362',
        ('n', 1): '5246989888565324691', ('p', 1): '5249267711585855438',
        ('k', 0): '5247117350309770313', ('q', 0): '5249501460885972330',
        ('r', 0): '5246846148894829473', ('b', 0): '5247007442096666148',
        ('n', 0): '5249315497391990602', ('p', 0): '5246903452348490154',
    }
    EMPTY = {1: '5247222577008519285', 0: '5249252279768364037'}
