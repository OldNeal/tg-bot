import hashlib
import json
import base64


ACHIEVEMENT_LIST_TAG = "displayed_achievements"
ACHIEVEMENT_CALLBACK_TAG = "~a"


def setting_tag_token(tag: str) -> str:
    digest = hashlib.sha256(tag.encode()).digest()[:8]
    return '~h' + base64.urlsafe_b64encode(digest).decode().rstrip('=')


def is_list_setting(parameter):
    return getattr(parameter, "value_type", None) == "list"


def revision(values):
    return hashlib.sha256(json.dumps(values, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]


def list_maximum(parameter):
    return parameter.max_items if parameter.max_items is not None else parameter.max_length
