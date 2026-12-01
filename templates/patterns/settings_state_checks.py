"""Regression checks for preserving settings navigation during FSM cleanup."""
from types import SimpleNamespace
from unittest import TestCase

from app.tg.fsm.utils import ChatFSM, MainFSM, NewsPaperFSM, OrganFSM
from app.tg.settings import selected_setting_group


class MemoryState:
    def __init__(self):
        self.data = {}

    async def get_data(self):
        return self.data.copy()

    async def set_data(self, data):
        self.data = data.copy()
        return self.data.copy()

    async def get_value(self, key, default=None):
        return self.data.get(key, default)

    async def update_data(self, **data):
        self.data.update(data)
        return self.data.copy()


def run_immediate(coroutine):
    # These checks use only in-memory async methods; no event loop or I/O needed.
    try:
        coroutine.send(None)
    except StopIteration as result:
        return result.value
    finally:
        coroutine.close()
    raise AssertionError('Unexpected external I/O')


class SettingsStateChecks(TestCase):
    def test_group_survives_parameter_and_prompt_cleanup_in_every_editor(self):
        cases = (
            (MainFSM, 'user_settings_group', 'user_setting_tag'),
            (ChatFSM, 'chat_settings_group', 'chat_setting_tag'),
            (OrganFSM, 'organ_settings_group', 'setting_tag'),
            (NewsPaperFSM, 'news_paper_settings_group', 'news_paper_setting_tag'),
        )
        groups = [
            SimpleNamespace(tag=tag, parametrs=[SimpleNamespace(
                tag=tag, value=True, is_hidden=False,
            )]) for tag in ('first', 'selected')
        ]
        for fsm_class, group_key, parameter_key in cases:
            with self.subTest(editor=fsm_class.__name__):
                state = MemoryState()
                fsm = fsm_class(state)
                state.data['other_module_key'] = 'untouched'
                run_immediate(fsm.update_data(**{
                    group_key: 'selected', parameter_key: 'flag',
                    'setting_subtag': 'nested', 'optional': None,
                }))
                run_immediate(fsm.save_message(123, 456))
                run_immediate(fsm.remove_value(parameter_key))
                run_immediate(fsm.remove_value('setting_subtag'))
                run_immediate(fsm.remove_message())
                # Reopening the settings screen can clean the parameter again.
                run_immediate(fsm.remove_value(parameter_key))
                selected_tag = run_immediate(fsm.get_value(group_key))
                self.assertEqual(selected_setting_group(groups, selected_tag).tag, 'selected')
                self.assertEqual(state.data['other_module_key'], 'untouched')
                self.assertIn(fsm.prefix + 'optional', state.data)
                self.assertNotIn(fsm.prefix + parameter_key, state.data)
                self.assertNotIn(fsm.prefix + parameter_key,
                                 state.data[fsm.prefix + 'state_keys'])
                self.assertIn(fsm.prefix + group_key,
                              state.data[fsm.prefix + 'state_keys'])

    def test_cleanup_matches_exact_key(self):
        state = MemoryState()
        fsm = OrganFSM(state)
        run_immediate(fsm.update_data(setting_tag='one', setting_tag_extra='two'))
        run_immediate(fsm.remove_value('setting_tag'))
        self.assertEqual(run_immediate(fsm.get_value('setting_tag_extra')), 'two')
        self.assertIn(fsm.prefix + 'setting_tag_extra',
                      state.data[fsm.prefix + 'state_keys'])
