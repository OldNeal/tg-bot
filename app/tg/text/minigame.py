from app.tg.text.base import BaseText
from app.validate.minigame import ChessBoardState, MiniGameRound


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

    @classmethod
    def chess_resigned(cls, white_turn: bool) -> str:
        side = 'Белые' if white_turn else 'Чёрные'
        winner = 'чёрные' if white_turn else 'белые'
        return f'🏳 {side} сдались. Победили {winner}. Новая партия: /chess'

    @classmethod
    def chess_board(cls, board: ChessBoardState):
        def pieces_text(pieces):
            return ' '.join(
                cls.html('♟️').custom_emoji(ChessEmodzi.TRANSPARENT[piece])
                for piece in pieces
            ) or '—'

        white = pieces_text(board.captured_by_white)
        black = pieces_text(board.captured_by_black)
        captures = f'<blockquote>Белые взяли: {white}\nЧёрные взяли: {black}</blockquote>'
        if board.finished:
            result = 'Ничья' if board.winner is None else ('Победили белые' if board.winner else 'Победили чёрные')
            return f'♟ {"Мат! " if board.is_checkmate else ""}{result}. Новая партия: /chess\n\n{captures}'
        turn = 'белых' if board.white_turn else 'чёрных'
        prompt = (f'Выбрано: {board.selected}. Зелёный — ход, красный — атака или защита. Нажмите на фигуру ещё раз, чтобы отменить выбор.'
                  if board.selected else 'Синим показаны ваши фигуры. Выберите фигуру.')
        return f'♟ {"Шах! " if board.is_check else ""}Ход {turn}. {prompt}\n\n{captures}'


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
