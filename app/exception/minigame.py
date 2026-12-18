from app.exception.base import BotError


class ChessSquareError(BotError):
    msg = 'Некорректная клетка'


class ChessExpiredError(BotError):
    msg = 'Эта партия устарела. Начните новую: /chess'


class ChessFinishedError(BotError):
    msg = 'Партия завершена. Начните новую: /chess'


class ChessCheckmateError(ChessFinishedError):
    msg = 'Мат. Партия завершена. Начните новую: /chess'


class ChessSelectedError(BotError):
    msg = 'Фигура уже выбрана'


class ChessMoveError(BotError):
    msg = 'Недопустимый ход'


class ChessKingInCheckError(ChessMoveError):
    msg = 'Этот ход оставляет короля под шахом. Защитите короля'


class ChessChoosePieceError(BotError):
    msg = 'Выберите фигуру стороны, которая ходит'


class ChessOpponentError(BotError):
    msg = 'Выберите другого игрока'


class ChessAwaitingOpponentError(BotError):
    msg = 'Сначала дождитесь, пока другой игрок примет вызов'
