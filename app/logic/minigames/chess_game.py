"""Работа с одной шахматной партией через библиотеку python-chess."""

import io

import chess
import chess.pgn


class ChessGame:
    """Партия в памяти с возможностью сохранить позицию и историю ходов."""

    def __init__(self, fen: str | None = None) -> None:
        self.board = chess.Board(fen) if fen is not None else chess.Board()
        if not self.board.is_valid():
            raise ValueError('Некорректная шахматная позиция')

    @property
    def fen(self) -> str:
        return self.board.fen()

    @property
    def turn(self) -> chess.Color:
        return self.board.turn

    @property
    def history(self) -> list[str]:
        """История ходов в формате UCI от начальной позиции партии."""
        return [move.uci() for move in self.board.move_stack]

    def to_pgn(self) -> str:
        """Вернуть партию в PGN, включая нестандартную начальную позицию."""
        return str(chess.pgn.Game.from_board(self.board))

    @classmethod
    def from_pgn(cls, pgn: str) -> 'ChessGame':
        """Восстановить основную линию одной партии из PGN."""
        stream = io.StringIO(pgn)
        game = chess.pgn.read_game(stream)
        if game is None or game.errors:
            raise ValueError('Некорректная шахматная партия в формате PGN')
        if chess.pgn.read_game(stream) is not None:
            raise ValueError('Ожидается одна партия в формате PGN')
        result = cls(game.board().fen())
        for move in game.mainline_moves():
            result.move(move.uci())
        return result

    def to_dict(self) -> dict[str, str | list[str]]:
        """Подготовить начальную позицию и ходы для сохранения, например в JSON."""
        return {'fen': self.board.root().fen(), 'moves': self.history}

    @classmethod
    def from_dict(cls, data: dict[str, str | list[str]]) -> 'ChessGame':
        """Восстановить партию, проверяя каждый сохранённый ход."""
        fen = data['fen']
        moves = data['moves']
        if not isinstance(fen, str) or not isinstance(moves, list):
            raise ValueError('Некорректные данные шахматной партии')
        game = cls(fen)
        for move in moves:
            if not isinstance(move, str):
                raise ValueError('Некорректный ход в истории партии')
            game.move(move)
        return game

    def legal_moves(self) -> list[str]:
        """Вернуть допустимые ходы в формате UCI."""
        return [move.uci() for move in self.board.legal_moves]

    def is_check(self) -> bool:
        return self.board.is_check()

    def is_checkmate(self) -> bool:
        return self.board.is_checkmate()

    def captured_pieces(self) -> tuple[list[str], list[str]]:
        """Вернуть фигуры, взятые белыми и чёрными, по истории партии."""
        position = self.board.root()
        captured_by_white, captured_by_black = [], []
        for move in self.board.move_stack:
            if position.is_en_passant(move):
                captured = chess.Piece(chess.PAWN, not position.turn)
            else:
                captured = position.piece_at(move.to_square)
            if captured:
                (captured_by_white if position.turn else captured_by_black).append(captured.symbol())
            position.push(move)
        return captured_by_white, captured_by_black

    def leaves_king_in_check(self, uci: str) -> bool:
        move = chess.Move.from_uci(uci)
        piece = self.board.piece_at(move.from_square)
        if piece and piece.piece_type == chess.PAWN and chess.square_rank(move.to_square) in (0, 7):
            move.promotion = chess.QUEEN
        return self.board.is_pseudo_legal(move) and self.board.is_into_check(move)

    def move(self, uci: str) -> chess.Move:
        """Проверить и выполнить ход в формате UCI."""
        return self.board.push_uci(uci)

    def move_san(self, san: str) -> chess.Move:
        """Проверить и выполнить ход в шахматной нотации SAN."""
        return self.board.push_san(san)

    def undo(self) -> chess.Move:
        """Отменить последний ход; при пустой истории возникает IndexError."""
        return self.board.pop()

    def outcome(self, *, claim_draw: bool = False) -> chess.Outcome | None:
        return self.board.outcome(claim_draw=claim_draw)

    def reset(self) -> None:
        self.board.reset()

    def __str__(self) -> str:
        return str(self.board)
