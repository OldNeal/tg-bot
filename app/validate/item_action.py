from hashlib import blake2s
from math import ceil
from time import time
from typing import Literal

from pydantic import AliasChoices, BaseModel, Field, JsonValue, ValidationError, field_validator, model_validator

from app.tg.settings import SETTING_INPUT_TYPES, coerce_setting_input, setting_input_type


class ItemActionArgument(BaseModel):
    name: str | None = None
    description: str | None = None
    prompt: str | None = None
    type_: str = Field(alias='type')
    location: Literal['arguments', 'body'] = 'arguments'
    required: bool = True
    order: int = Field(default=0, ge=0)
    min_length: int | None = Field(default=None, ge=0)
    max_length: int | None = Field(default=None, ge=0)
    min_value: int | float | None = None
    max_value: int | float | None = None
    pattern: str | None = None
    allowed_values: list[JsonValue] | None = None
    choices: dict[str, str] | None = Field(default=None, validation_alias=AliasChoices('choices', 'choises'))

    @model_validator(mode='before')
    @classmethod
    def apply_value_type(cls, data):
        if isinstance(data, dict) and data.get('value_type'):
            return data | {'type': data['value_type']}
        return data

    @field_validator('type_')
    @classmethod
    def normalize_type(cls, value: str) -> str:
        normalized = setting_input_type(value)
        if normalized not in SETTING_INPUT_TYPES and normalized not in ('user', 'users'):
            raise ValueError('Unsupported item action argument type')
        return normalized

    @property
    def is_user(self) -> bool:
        return self.type_ in ('user', 'users')

    def options(self) -> list[tuple[str, JsonValue]]:
        if self.choices:
            return [(label, coerce_setting_input(raw, self)) for raw, label in self.choices.items()]
        if self.allowed_values is not None:
            return [(str(value), value) for value in self.allowed_values]
        if self.type_ == 'bool':
            return [('Да', True), ('Нет', False)]
        return []

    @model_validator(mode='after')
    def validate_choices(self):
        if not self.is_user and self.choices:
            self.options()
        return self


class ItemActionMetadata(BaseModel):
    button_text: str = Field(min_length=1)
    allow_multiple: bool = True
    button_emoji: str | None = None
    description: str | None = None
    arguments: dict[str, ItemActionArgument] = Field(default_factory=dict)

    @model_validator(mode='after')
    def validate_body_arguments(self):
        for key, parameter in self.arguments.items():
            if parameter.location == 'body' and (key != 'purpose_user_id' or not parameter.is_user):
                raise ValueError('Invalid item action body argument')
        return self


class ItemActionDraft(BaseModel):
    id: str
    action: str
    stack_id: int
    metadata: ItemActionMetadata
    quantity: int = Field(default=1, ge=1)
    values: dict[str, JsonValue] = Field(default_factory=dict)
    skipped: list[str] = Field(default_factory=list)

    @model_validator(mode='after')
    def validate_quantity(self):
        if not self.metadata.allow_multiple and self.quantity != 1:
            raise ValueError('This action only allows one item')
        return self

    @model_validator(mode='before')
    @classmethod
    def restore_legacy_skips(cls, data):
        if isinstance(data, dict) and 'skipped' not in data and isinstance(data.get('values'), dict):
            values = data['values']
            return data | {
                'values': {key: value for key, value in values.items() if value is not None},
                'skipped': [key for key, value in values.items() if value is None],
            }
        return data

    @property
    def step(self) -> int:
        return len(self.values) + len(self.skipped)

    @property
    def next_argument(self) -> tuple[str, ItemActionArgument] | None:
        pending = (
            (key, parameter) for key, parameter in self.metadata.arguments.items()
            if key not in self.values and key not in self.skipped
        )
        return min(pending, key=lambda entry: entry[1].order, default=None)

    def dump(self):
        return self.model_dump(mode='json', by_alias=True)


def action_token(tag: str) -> str:
    return blake2s(tag.encode(), digest_size=8).hexdigest()


def instance_options(stacks, actions, tag):
    options = {}
    for stack in stacks:
        state = stack.data.get('_item_state', {})
        mode = state.get('mode')
        seconds = ceil(state.get('ready_at', 0) - time())
        if mode:
            label = actions[mode].button_text if mode in actions else mode
        elif seconds > 0:
            label = f'Перезарядка · {seconds} с'
        else:
            label = 'Готов'
        key = f'{tag}:{stack.id}'
        options[key] = ItemActionMetadata(button_text=f'№{stack.id} · {label}')
    return options


def item_actions(actions: dict) -> dict[str, ItemActionMetadata]:
    result = {}
    for tag, metadata in actions.items():
        try:
            action = ItemActionMetadata.model_validate(metadata)
        except ValidationError:
            continue
        if action.button_text.strip():
            result[tag] = action
    return result
