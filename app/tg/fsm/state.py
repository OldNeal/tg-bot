from aiogram.fsm.state import State, StatesGroup

class MainState(StatesGroup):
    users_search = State()
    settings = State()
    setting_text = State()
    discord_link = State()
    link_code = State()

class OrganState(StatesGroup):
    create = State()
    settings = State()
    titul = State()
    search = State()
    setting_subparameter = State()
    setting_text = State()

class WikiState(StatesGroup):
    search = State()

class StatsState(StatesGroup):
    search = State()

class NewsPaperState(StatesGroup):
    search = State()
    settings = State()
    setting_text = State()
    create = State()

class QuestionState(StatesGroup):
    create = State()
    edit = State()
    json_create = State()
    moderation_edit = State()
    moderation_reason = State()

class ItemState(StatesGroup):
    quantity = State()
    transfer_select = State()
    transfer = State()
    transfer_quantity = State()
    transfer_recipient = State()

class BeyonderState(StatesGroup):
    method_action_study = State()


class PromoCodeState(StatesGroup):
    input = State()
    confirm = State()
    items = State()
    quantity = State()


class ChatState(StatesGroup):
    settings = State()
    setting_text = State()


class AccountLinkState(StatesGroup):
    discord_id = State()
    code = State()
