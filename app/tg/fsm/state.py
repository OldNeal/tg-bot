from aiogram.fsm.state import State, StatesGroup

class HelpState(StatesGroup):
    llm_question = State('ai_question')

class LLMChatState(StatesGroup):
    # Сохранённые в FSM имена используются действующими диалогами.
    waiting = State('waiting', group_name='AIChatState')
    generating = State('generating', group_name='AIChatState')


class MainState(StatesGroup):
    setting_list_input = State()
    users_search = State()
    settings = State()
    setting_text = State()
    discord_link = State()
    link_code = State()

class OrganState(StatesGroup):
    setting_list_input = State()
    recruit_search = State()
    create = State()
    settings = State()
    titul = State()
    search = State()
    setting_subparameter = State()
    setting_text = State()

class OrganFeaturesState(StatesGroup):
    input = State()
    confirm = State()

class WikiState(StatesGroup):
    search = State()

class StatsState(StatesGroup):
    search = State()

class NewsPaperState(StatesGroup):
    setting_list_input = State()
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
    pending_edit = State()
    report = State()
    report_moderation_reason = State()

class ItemState(StatesGroup):
    quantity = State()
    transfer_select = State()
    use_select = State()
    unified_select = State()
    unified_points = State()
    unified_confirm = State()
    transfer = State()
    transfer_quantity = State()
    transfer_recipient = State()
    letter_text = State()
    action_quantity = State()
    action_input = State()
    action_confirm = State()


class ShopState(StatesGroup):
    quantity = State()
    confirm = State()


class BeyonderState(StatesGroup):
    other_path = State()
    method_action_study = State()
    meditation_input = State()
    meditation_confirm = State()
    history_input = State()
    history_confirm = State()


class PromoCodeState(StatesGroup):
    input = State()
    confirm = State()
    items = State()
    quantity = State()
    buffs = State()
    buff_input = State()


class ChatState(StatesGroup):
    setting_list_input = State()
    settings = State()
    setting_text = State()


class AccountLinkState(StatesGroup):
    discord_id = State()
    code = State()


class BuffAdminState(StatesGroup):
    menu = State()
    input = State()
    confirm = State()
