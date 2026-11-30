from aiogram.fsm.state import State, StatesGroup

from app.tg.fsm.utils import FSMUtils


class ProfileCardState(StatesGroup):
    caption = State()


class ProfileCardFSM(FSMUtils):
    prefixs = ['profile_card']
