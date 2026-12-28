from __future__ import annotations

import typing

from clientele import api as clientele_api
from . import config, schemas

client = clientele_api.APIClient(config=config.Config())
ai_client = clientele_api.APIClient(config=config.Config(timeout=300.0))


_quest_errors = {
    code: schemas.BaseExceptionResponse
    for code in (403, 404, 419, 420, 427, 432, 437, 458, 475, 500)
}
_quest_errors[422] = schemas.HTTPValidationError


@client.get('/organ/quest', response_map={200: schemas.AnswerOrganQuest, **_quest_errors})
async def organ_quest(result: schemas.AnswerOrganQuest | schemas.BaseExceptionResponse | schemas.HTTPValidationError):
    return result


@client.get('/organ/quest/ranking', response_map={200: schemas.AnswerOrganQuestRanking, **_quest_errors})
async def organ_quest_ranking(
    result: schemas.AnswerOrganQuestRanking | schemas.BaseExceptionResponse | schemas.HTTPValidationError | None,
    weeks_ago: int = 0, page: int = 0, per_page: int = 10,
):
    return result


_action_errors = {
    code: schemas.BaseExceptionResponse
    for code in (400, 403, 404, 409, 422, 430, 432, 437, 438, 439, 453, 456, 472, 481, 500)
}


@client.get('/actions', response_map={200: schemas.ActionList, **_action_errors})
async def list_actions(result: schemas.ActionList | schemas.BaseExceptionResponse):
    return result


@client.post('/actions/execute', response_map={200: schemas.AnswerAction, **_action_errors})
async def _execute_action(result: schemas.AnswerAction | schemas.BaseExceptionResponse, data: schemas.QueryAction):
    return result


async def execute_action(
    query: schemas.QueryAction, request_id: str | None = None, *, headers: dict[str, str] | None = None,
) -> schemas.AnswerAction | schemas.BaseExceptionResponse:
    request_headers = dict(headers or {})
    if request_id is not None:
        request_headers['request_id'] = request_id
    return await _execute_action(query, headers=request_headers)


@client.get('/admin/buffs/catalog', response_map={200: schemas.ResponseAdminBuffCatalogAdminBuffsCatalogGet, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 500: schemas.BaseExceptionResponse})
async def admin_buff_catalog(
    result: schemas.ResponseAdminBuffCatalogAdminBuffsCatalogGet | schemas.BaseExceptionResponse | schemas.HTTPValidationError,
) -> schemas.ResponseAdminBuffCatalogAdminBuffsCatalogGet | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.get('/admin/buffs', response_map={200: schemas.BuffGrantPage, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 500: schemas.BaseExceptionResponse})
async def admin_buff_list(
    result: schemas.BuffGrantPage | schemas.BaseExceptionResponse | schemas.HTTPValidationError,
    page: int | None = None,
    per_page: int | None = None,
) -> schemas.BuffGrantPage | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.post('/admin/buffs/grant', response_map={200: schemas.BuffGrantInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 500: schemas.BaseExceptionResponse})
async def admin_buff_grant(
    result: schemas.BuffGrantInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError,
    data: schemas.BuffGrantInput,
) -> schemas.BuffGrantInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.post('/admin/buffs/{grant_id}/revoke', response_map={200: schemas.BuffGrantInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 500: schemas.BaseExceptionResponse})
async def admin_buff_revoke(
    result: schemas.BuffGrantInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError,
    grant_id: int,
) -> schemas.BuffGrantInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.get('/buffs', response_map={200: schemas.BuffPage, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})
async def buff_list(
    result: schemas.BuffPage | schemas.BaseExceptionResponse | schemas.HTTPValidationError,
    history: bool | None = None,
    page: int | None = None,
    per_page: int | None = None,
) -> schemas.BuffPage | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.get('/organ/buffs', response_map={200: schemas.BuffPage, **_action_errors})
async def organ_buff_list(
    result: schemas.BuffPage | schemas.BaseExceptionResponse,
    history: bool | None = None,
    page: int | None = None,
    per_page: int | None = None,
) -> schemas.BuffPage | schemas.BaseExceptionResponse:
    return result


@client.get('/buffs/{definition}', response_map={200: schemas.BuffInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 500: schemas.BaseExceptionResponse})
async def buff_detail(
    result: schemas.BuffInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError,
    definition: str,
    history: bool | None = None,
) -> schemas.BuffInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.get('/player/question/author/count', response_map={200: schemas.AnswerQuestionAuthorCount, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 500: schemas.BaseExceptionResponse})
async def question_author_count_player_question_author_count_get(result: schemas.AnswerQuestionAuthorCount | schemas.BaseExceptionResponse | schemas.HTTPValidationError, author_user_id: int) -> schemas.AnswerQuestionAuthorCount | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.get('/health/postgres', response_map={200: schemas.PingResponse})
async def ping_postgres(result: schemas.PingResponse) -> schemas.PingResponse:
    return result


@client.get('/health/redis', response_map={200: schemas.PingResponse})
async def ping_redis(result: schemas.PingResponse) -> schemas.PingResponse:
    return result



@client.get("/settings", response_map={200: schemas.AnswerSettingsMetadata, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def settings_metadata_settings_get(result: schemas.AnswerSettingsMetadata | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerSettingsMetadata | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Settings Metadata
    """
    return result



@client.get("/settings/types", response_map={200: schemas.AnswerSettingTypes, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_types_settings_types_get(result: schemas.AnswerSettingTypes | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerSettingTypes | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Setting Types
    """
    return result



@client.get("/settings/groups", response_map={200: schemas.AnswerSettingGroups, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_groups_settings_groups_get(result: schemas.AnswerSettingGroups | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerSettingGroups | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Setting Groups
    """
    return result



@client.get("/settings/type", response_map={200: schemas.AnswerSettingTypeMetadata, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_type_metadata_settings_type_get(result: schemas.AnswerSettingTypeMetadata | schemas.BaseExceptionResponse | schemas.HTTPValidationError, type_: typing.Annotated[str, clientele_api.Query(alias="type")]) -> schemas.AnswerSettingTypeMetadata | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Setting Type Metadata
    """
    return result



@client.get("/settings/name", response_map={200: schemas.SettingParametrMetadata, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_name_settings_name_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.SettingParametrMetadata, type_: typing.Annotated[str, clientele_api.Query(alias="type")], tag: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.SettingParametrMetadata:
    """Setting Name
    """
    return result



@client.get("/settings/group", response_map={200: schemas.AnswerSettingGroupMetadata, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_group_metadata_settings_group_get(result: schemas.AnswerSettingGroupMetadata | schemas.BaseExceptionResponse | schemas.HTTPValidationError, tag: str) -> schemas.AnswerSettingGroupMetadata | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Setting Group Metadata
    """
    return result



@client.get("/info", response_map={200: schemas.AnswerProfileInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_info_info_get(result: schemas.AnswerProfileInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerProfileInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Info
    """
    return result


@client.put("/user/update", response_map={200: schemas.AnswerUserBody, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_new_user_update_put(result: schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryUserUpdate) -> schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User New
    """
    return result



@client.get("/user", response_map={200: schemas.AnswerUserBody, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_telegram_user_get(result: schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, tg_id: typing.Optional[int] = None) -> schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Telegram
    """
    return result



@client.get("/user/search", response_map={200: schemas.AnswerUsersBody, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_search_user_search_get(result: schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: typing.Optional[int] = None, tg_id: typing.Optional[int] = None, ds_id: typing.Optional[int] = None, username: typing.Optional[str] = None, name: typing.Optional[str] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, without_organ: typing.Optional[bool] = None) -> schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Search
    """
    return result



@client.get("/user/list", response_map={200: schemas.AnswerUsersBody, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_list_user_list_get(result: schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, without_organ: typing.Optional[bool] = None) -> schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User List
    """
    return result


@client.patch("/user/delete", response_map={200: schemas.AnswerUserBody, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_delete_user_delete_patch(result: schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int) -> schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Delete
    """
    return result


@client.put("/chat/update", response_map={200: schemas.AnswerChatBody, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_update_chat_update_put(result: schemas.AnswerChatBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryChatUpdate) -> schemas.AnswerChatBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Chat Update
    """
    return result


@client.put("/discord/server/update", response_map={200: schemas.AnswerDiscordServerBody, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def discord_server_update_discord_server_update_put(result: schemas.AnswerDiscordServerBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryDiscordServerUpdate) -> schemas.AnswerDiscordServerBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Discord Server Update
    """
    return result



@client.get("/chat", response_map={200: schemas.AnswerChatBody, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_telegram_chat_get(result: schemas.AnswerChatBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, tg_id: typing.Optional[int] = None) -> schemas.AnswerChatBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Chat Telegram
    """
    return result



@client.delete("/chat", response_map={200: schemas.AnswerChatBody, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_delete_chat_delete(result: schemas.AnswerChatBody | schemas.BaseExceptionResponse, tg_id: typing.Optional[int] = None) -> schemas.AnswerChatBody | schemas.BaseExceptionResponse:
    """Chat Delete
    """
    return result


@client.post("/chat/settings", response_map={200: schemas.AnswerChatSetting, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings_chat_settings_post(result: schemas.AnswerChatSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerChatSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Chat Settings
    """
    return result


@client.post("/chat/settings/values", response_map={200: schemas.AnswerChatSettingValues, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings_values_chat_settings_values_post(result: schemas.AnswerChatSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerChatSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Chat Settings Values
    """
    return result


@client.patch("/chat/settings/redact", response_map={200: schemas.AnswerChatSetting, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings_redact_chat_settings_redact_patch(result: schemas.AnswerChatSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryChatSetting) -> schemas.AnswerChatSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Chat Settings Redact
    """
    return result


@client.patch("/chat/settings/default", response_map={200: schemas.AnswerChatSetting, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings_default_chat_settings_default_patch(result: schemas.AnswerChatSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryChatSettingDefault) -> schemas.AnswerChatSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Chat Settings Default
    """
    return result


@client.post("/user/settings", response_map={200: schemas.AnswerUserSetting, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings_user_settings_post(result: schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings
    """
    return result


@client.post("/user/settings/values", response_map={200: schemas.AnswerUserSettingValues, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings_values_user_settings_values_post(result: schemas.AnswerUserSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerUserSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings Values
    """
    return result


@client.patch("/user/settings/redact", response_map={200: schemas.AnswerUserSetting, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings_redact_user_settings_redact_patch(result: schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryUserSetting) -> schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings Redact
    """
    return result


@client.patch("/user/settings/default", response_map={200: schemas.AnswerUserSetting, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings_default_user_settings_default_patch(result: schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryUserSettingDefault) -> schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings Default
    """
    return result


@client.post("/account-links", response_map={201: schemas.AccountLinkResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def account_link_create_account_links_post(result: schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.CreateAccountLink) -> schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Account Link Create
    """
    return result



@client.delete("/account-links", response_map={403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def account_link_unlink_account_links_delete(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Account Link Unlink
    """
    return result



@client.get("/account-links/current", response_map={200: schemas.CurrentAccountLink, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def account_link_current_account_links_current_get(result: schemas.BaseExceptionResponse | schemas.CurrentAccountLink | schemas.HTTPValidationError) -> schemas.BaseExceptionResponse | schemas.CurrentAccountLink | schemas.HTTPValidationError:
    """Account Link Current
    """
    return result


@client.post("/account-links/{request_id}/close", response_map={200: schemas.AccountLinkResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def account_link_close_account_links(result: schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError, request_id: str) -> schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Account Link Close
    """
    return result



@client.get("/account-links/{request_id}", response_map={200: schemas.AccountLinkResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def account_link_status_account_links(result: schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError, request_id: str) -> schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Account Link Status
    """
    return result


@client.post("/account-links/{request_id}/confirm/discord", response_map={200: schemas.AccountLinkResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def account_link_confirm_discord_account_links(result: schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.ConfirmDiscordAccountLink, request_id: str) -> schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Account Link Confirm Discord
    """
    return result


@client.post("/account-links/{request_id}/confirm/telegram", response_map={200: schemas.AccountLinkResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def account_link_confirm_telegram_account_links(result: schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.ConfirmTelegramAccountLink, request_id: str) -> schemas.AccountLinkResponse | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Account Link Confirm Telegram
    """
    return result


@client.patch("/activity", response_map={200: schemas.AnswerActivityPoints, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_activity_patch(result: schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError, message_count: typing.Optional[int] = None) -> schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points
    """
    return result


@client.patch("/activity/voice", response_map={200: schemas.AnswerActivityPoints, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 480: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_voice_activity_voice_patch(result: schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError, voice_minutes: int) -> schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Voice
    """
    return result



@client.get("/activity/points", response_map={200: schemas.AnswerActivityPoints, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_count_activity_points_get(result: schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Count
    """
    return result



@client.get("/activity/limit", response_map={200: schemas.AnswerActivityPointsLimit, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_limit_activity_limit_get(result: schemas.AnswerActivityPointsLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerActivityPointsLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Limit
    """
    return result


@client.patch("/activity/limit/reset", response_map={200: schemas.AnswerActivityPointsLimitReset, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_limit_reset_activity_limit_reset_patch(result: schemas.AnswerActivityPointsLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int) -> schemas.AnswerActivityPointsLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Limit Reset
    """
    return result


@client.patch("/activity/limit/reset/global", response_map={200: schemas.AnswerActivityPointsGlobalLimitReset, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_limit_reset_global_activity_limit_reset_global_patch(result: schemas.AnswerActivityPointsGlobalLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerActivityPointsGlobalLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Limit Reset Global
    """
    return result


@client.post("/achievements/metrics/restore", response_map={200: schemas.AnswerMetricsRestore, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_metrics_restore_achievements_metrics_restore_post(result: schemas.AnswerMetricsRestore | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerMetricsRestore | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Achievement Metrics Restore
    """
    return result



@client.get("/achievements/catalog", response_map={200: schemas.ResponseAchievementCatalogAchievementsCatalogGet, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_catalog_achievements_catalog_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseAchievementCatalogAchievementsCatalogGet) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseAchievementCatalogAchievementsCatalogGet:
    """Achievement Catalog
    """
    return result



@client.get("/achievements/collection", response_map={200: schemas.ResponseAchievementCollectionAchievementsCollectionGet, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_collection_achievements_collection_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseAchievementCollectionAchievementsCollectionGet) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseAchievementCollectionAchievementsCollectionGet:
    """Achievement Collection
    """
    return result



@client.get("/achievements/collection/pages", response_map={200: schemas.AchievementSeriesPage, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_collection_pages_achievements_collection_pages_get(result: schemas.AchievementSeriesPage | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, show_all: typing.Optional[bool] = None, sort_progress: typing.Optional[bool] = None) -> schemas.AchievementSeriesPage | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Achievement Collection Pages
    """
    return result



@client.get("/achievements/balance", response_map={200: schemas.AchievementBalance, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_balance_achievements_balance_get(result: schemas.AchievementBalance | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AchievementBalance | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Achievement Balance
    """
    return result



@client.get("/achievements/stats", response_map={200: schemas.AchievementStatistics, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_statistics_achievements_stats_get(result: schemas.AchievementStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AchievementStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Achievement Statistics
    """
    return result


@client.put("/achievements/showcase", response_map={200: schemas.AchievementShowcase, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_showcase_achievements_showcase_put(result: schemas.AchievementShowcase | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.AchievementShowcase) -> schemas.AchievementShowcase | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Achievement Showcase
    """
    return result



@client.get("/achievements/{code}", response_map={200: schemas.ResponseAchievementInfoAchievementsCodeGet, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def achievement_info_achievements(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseAchievementInfoAchievementsCodeGet, code: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseAchievementInfoAchievementsCodeGet:
    """Achievement Info
    """
    return result



@client.get("/beyonder/info", response_map={200: schemas.AnswerBeyonderInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_info_beyonder_info_get(result: schemas.AnswerBeyonderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerBeyonderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Info
    """
    return result


@client.put("/beyonder/drink", response_map={200: schemas.AnswerRedactSeq, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_drink_beyonder_drink_put(result: schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: typing.Optional[int] = None, path_name: typing.Optional[str] = None, path_id: typing.Optional[int] = None, seq: typing.Optional[int] = None) -> schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Drink
    """
    return result


@client.patch("/beyonder/upseq", response_map={200: schemas.AnswerRedactSeq, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_upseq_beyonder_upseq_patch(result: schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: typing.Optional[int] = None, path_name: typing.Optional[str] = None, seq: typing.Optional[int] = None) -> schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Upseq
    """
    return result


@client.patch("/beyonder/downseq", response_map={200: schemas.AnswerRedactSeq, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_dowseq_beyonder_downseq_patch(result: schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: typing.Optional[int] = None, path_name: typing.Optional[str] = None, seq: typing.Optional[int] = None) -> schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Dowseq
    """
    return result



@client.get("/beyonder/sistem/info", response_map={200: schemas.AnswerBeyonderSistemInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_sistem_info_beyonder_sistem_info_get(result: schemas.AnswerBeyonderSistemInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerBeyonderSistemInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Sistem Info
    """
    return result



@client.get("/beyonder/time/info", response_map={200: schemas.AnswerTimeInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_time_info_beyonder_time_info_get(result: schemas.AnswerTimeInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, to_raise: typing.Optional[bool] = None) -> schemas.AnswerTimeInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Time Info
    """
    return result


@client.patch("/beyonder/time/replace", response_map={200: schemas.AnswerTimeReplace, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_time_replace_beyonder_time_replace_patch(result: schemas.AnswerTimeReplace | schemas.BaseExceptionResponse | schemas.HTTPValidationError, date: str, purpose_user_id: typing.Optional[int] = None) -> schemas.AnswerTimeReplace | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Time Replace
    """
    return result


@client.patch("/beyonder/time/redact", response_map={200: schemas.AnswerTimeRedact, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_time_redact_beyonder_time_redact_patch(result: schemas.AnswerTimeRedact | schemas.BaseExceptionResponse | schemas.HTTPValidationError, seconds: float, operator: str, purpose_user_id: typing.Optional[int] = None) -> schemas.AnswerTimeRedact | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Time Redact
    """
    return result


@client.post("/beyonder/kill", response_map={200: schemas.AnswerBody, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_kill_beyonder_kill_post(result: schemas.AnswerBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: typing.Optional[int] = None) -> schemas.AnswerBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Kill
    """
    return result


@client.post("/beyonder/method_action/study", response_map={200: schemas.AnswerStudyMethodAction, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_study_method_action_beyonder_method_action_study_post(result: schemas.AnswerStudyMethodAction | schemas.BaseExceptionResponse | schemas.HTTPValidationError, points: int) -> schemas.AnswerStudyMethodAction | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Study Method Action
    """
    return result



@client.post("/beyonder/meditate", response_map={
    200: schemas.AnswerMeditation,
    403: schemas.BaseExceptionResponse,
    422: schemas.HTTPValidationError,
    430: schemas.BaseExceptionResponse,
    433: schemas.BaseExceptionResponse,
    434: schemas.BaseExceptionResponse,
    439: schemas.BaseExceptionResponse,
    453: schemas.BaseExceptionResponse,
    454: schemas.BaseExceptionResponse,
    455: schemas.BaseExceptionResponse,
    456: schemas.BaseExceptionResponse,
    457: schemas.BaseExceptionResponse,
    471: schemas.BaseExceptionResponse,
    472: schemas.BaseExceptionResponse,
})
async def beyonder_meditate_beyonder_meditate_post(
    result: schemas.AnswerMeditation | schemas.BaseExceptionResponse | schemas.HTTPValidationError,
    points: int,
) -> schemas.AnswerMeditation | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.get("/beyonder/list", response_map={200: schemas.AnswerBeyonderList, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_list_beyonder_list_get(result: schemas.AnswerBeyonderList | schemas.BaseExceptionResponse | schemas.HTTPValidationError, path_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerBeyonderList | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder List
    """
    return result



@client.get("/beyonder/history/{purpose_user_id}", response_map={200: schemas.AdvancementHistory, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def advancement_history_beyonder_history(result: schemas.AdvancementHistory | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AdvancementHistory | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Advancement History
    """
    return result


@client.post("/beyonder/history/{purpose_user_id}", response_map={200: schemas.AdvancementEntry, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def advancement_create_beyonder_history(result: schemas.AdvancementEntry | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.CreateAdvancement, purpose_user_id: int) -> schemas.AdvancementEntry | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Advancement Create
    """
    return result


@client.post("/beyonder/history/restore", response_map={200: schemas.AdvancementRestoreResult, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def advancement_restore_beyonder_history_restore_post(result: schemas.AdvancementRestoreResult | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AdvancementRestoreResult | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Advancement Restore
    """
    return result


@client.post("/beyonder/history/restore-all", response_map={200: schemas.AdvancementRestoreResult, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def advancement_restore_all_beyonder_history_restore_all_post(result: schemas.AdvancementRestoreResult | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AdvancementRestoreResult | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Advancement Restore All
    """
    return result



@client.get("/organ/chronicle", response_map={200: schemas.AnswerOrganChronicle, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 475: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_chronicle_organ_chronicle_get(result: schemas.AnswerOrganChronicle | schemas.BaseExceptionResponse | schemas.HTTPValidationError, organ_id: typing.Optional[int] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, event_type: typing.Optional[str] = None, participant_id: typing.Optional[int] = None, occurred_from: typing.Optional[str] = None, occurred_before: typing.Optional[str] = None) -> schemas.AnswerOrganChronicle | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Chronicle
    """
    return result


@client.post("/organ/chronicle/restore", response_map={200: schemas.OrganChronicleRestoreResult, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_chronicle_restore_organ_chronicle_restore_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganChronicleRestoreResult) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganChronicleRestoreResult:
    """Organ Chronicle Restore
    """
    return result



@client.get("/organ/chronicle/{event_id}", response_map={200: schemas.OrganEvent, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_chronicle_event_organ_chronicle(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganEvent, event_id: int, organ_id: typing.Optional[int] = None) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganEvent:
    """Organ Chronicle Event
    """
    return result


@client.post("/organ/member", response_map={200: schemas.AnswerMemberInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_member_organ_member_post(result: schemas.AnswerMemberInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: typing.Optional[int] = None) -> schemas.AnswerMemberInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Member
    """
    return result



@client.get("/organ/search", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_search_organ_search_get(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, applications_only: typing.Optional[bool] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Search
    """
    return result


@client.post("/organ/info", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_info_organ_info_post(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: typing.Optional[int] = None, member_user_id: typing.Optional[int] = None) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Info
    """
    return result


@client.post("/organ/info/members", response_map={200: schemas.AnswerOrganInfoMembers, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_info_members_organ_info_members_post(result: schemas.AnswerOrganInfoMembers | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: typing.Optional[int] = None, member_user_id: typing.Optional[int] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerOrganInfoMembers | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Info Members
    """
    return result


@client.post("/organ/info/description", response_map={200: schemas.AnswerOrganInfoDescription, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_info_description_organ_info_description_post(result: schemas.AnswerOrganInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: typing.Optional[int] = None, member_user_id: typing.Optional[int] = None) -> schemas.AnswerOrganInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Info Description
    """
    return result



@client.get("/organ/list", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_list_organ_list_get(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, applications_only: typing.Optional[bool] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ List
    """
    return result



@client.get("/organ/top/members", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_top_members_organ_top_members_get(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Top Members
    """
    return result



@client.get("/organ/top/days", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_top_days_organ_top_days_get(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Top Days
    """
    return result


@client.put("/organ/login", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_login_organ_login_put(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Login
    """
    return result



@client.get("/organ/announcements/access", response_map={200: schemas.AnswerOrganAnnouncementAccess, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_announcement_access_organ_announcements_access_get(result: schemas.AnswerOrganAnnouncementAccess | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerOrganAnnouncementAccess | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Announcement Access
    """
    return result


@client.post("/organ/announcements", response_map={202: schemas.AnswerOrganAnnouncement, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_announcement_send_organ_announcements_post(result: schemas.AnswerOrganAnnouncement | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryOrganAnnouncement) -> schemas.AnswerOrganAnnouncement | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Announcement Send
    """
    return result



@client.get("/organ/invitations", response_map={200: schemas.AnswerOrganInvitations, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 475: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_invitation_list_organ_invitations_get(result: schemas.AnswerOrganInvitations | schemas.BaseExceptionResponse | schemas.HTTPValidationError, scope: typing.Optional[str] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerOrganInvitations | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Invitation List
    """
    return result


@client.post("/organ/invitations", response_map={201: schemas.OrganInvitation, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_invitation_create_organ_invitations_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganInvitation, purpose_user_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganInvitation:
    """Organ Invitation Create
    """
    return result



@client.get("/organ/invitations/{invitation_id}", response_map={200: schemas.OrganInvitation, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_invitation_get_organ_invitations(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganInvitation, invitation_id: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganInvitation:
    """Organ Invitation Get
    """
    return result



@client.delete("/organ/invitations/{invitation_id}", response_map={403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_invitation_revoke_organ_invitations(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError, invitation_id: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Invitation Revoke
    """
    return result


@client.post("/organ/invitations/{invitation_id}/accept", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_invitation_accept_organ_invitations(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, invitation_id: str) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Invitation Accept
    """
    return result


@client.post("/organ/invitations/{invitation_id}/decline", response_map={403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_invitation_decline_organ_invitations(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError, invitation_id: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Invitation Decline
    """
    return result



@client.get("/organ/applications", response_map={200: schemas.AnswerOrganApplications, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 475: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_application_list_organ_applications_get(result: schemas.AnswerOrganApplications | schemas.BaseExceptionResponse | schemas.HTTPValidationError, scope: typing.Optional[str] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerOrganApplications | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Application List
    """
    return result


@client.post("/organ/applications", response_map={201: schemas.OrganApplication, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_application_create_organ_applications_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganApplication, organ_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganApplication:
    """Organ Application Create
    """
    return result



@client.get("/organ/applications/{application_id}", response_map={200: schemas.OrganApplication, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_application_get_organ_applications(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganApplication, application_id: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.OrganApplication:
    """Organ Application Get
    """
    return result



@client.delete("/organ/applications/{application_id}", response_map={403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_application_revoke_organ_applications(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError, application_id: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Application Revoke
    """
    return result


@client.post("/organ/applications/{application_id}/accept", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_application_accept_organ_applications(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, application_id: str) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Application Accept
    """
    return result


@client.post("/organ/applications/{application_id}/decline", response_map={403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_application_decline_organ_applications(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError, application_id: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Application Decline
    """
    return result



@client.get("/organ/warehouses", response_map={200: schemas.ResponseWarehouseListOrganWarehousesGet, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_list_organ_warehouses_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseWarehouseListOrganWarehousesGet) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseWarehouseListOrganWarehousesGet:
    """Warehouse List
    """
    return result


@client.post("/organ/warehouses", response_map={201: schemas.WarehouseInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_create_organ_warehouses_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseInfo, data: schemas.WarehouseName) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseInfo:
    """Warehouse Create
    """
    return result


@client.post("/organ/warehouses/transfer", response_map={200: schemas.WarehouseTransferResult, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_transfer_organ_warehouses_transfer_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseTransferResult, data: schemas.WarehouseTransfer) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseTransferResult:
    """Warehouse Transfer
    """
    return result



@client.get("/organ/warehouses/{warehouse_id}", response_map={200: schemas.WarehouseContents, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 475: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_contents_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseContents, warehouse_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseContents:
    """Warehouse Contents
    """
    return result


@client.patch("/organ/warehouses/{warehouse_id}", response_map={200: schemas.WarehouseInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_rename_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseInfo, data: schemas.WarehouseName, warehouse_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseInfo:
    """Warehouse Rename
    """
    return result



@client.delete("/organ/warehouses/{warehouse_id}", response_map={403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_delete_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError, warehouse_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Warehouse Delete
    """
    return result



@client.get("/organ/warehouses/{warehouse_id}/settings", response_map={200: schemas.WarehouseSettings, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_settings_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettings, warehouse_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettings:
    """Warehouse Settings
    """
    return result



@client.get("/organ/warehouses/{warehouse_id}/settings/values", response_map={200: schemas.WarehouseSettingsValues, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_settings_values_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettingsValues, warehouse_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettingsValues:
    """Warehouse Settings Values
    """
    return result


@client.patch("/organ/warehouses/{warehouse_id}/settings/redact", response_map={200: schemas.WarehouseSettings, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_settings_redact_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettings, data: schemas.QueryOrganSetting, warehouse_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettings:
    """Warehouse Settings Redact
    """
    return result


@client.patch("/organ/warehouses/{warehouse_id}/settings/default", response_map={200: schemas.WarehouseSettings, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_settings_default_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettings, data: schemas.QueryWarehouseSettingDefault, warehouse_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseSettings:
    """Warehouse Settings Default
    """
    return result



@client.get("/organ/warehouses/{warehouse_id}/access/{member_user_id}", response_map={200: schemas.WarehouseAccessOverride, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_access_get_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseAccessOverride, warehouse_id: int, member_user_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseAccessOverride:
    """Warehouse Access Get
    """
    return result


@client.put("/organ/warehouses/{warehouse_id}/access/{member_user_id}", response_map={200: schemas.WarehouseAccessOverride, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def warehouse_access_replace_organ_warehouses(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseAccessOverride, data: schemas.WarehouseAccessOverride, warehouse_id: int, member_user_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.WarehouseAccessOverride:
    """Warehouse Access Replace
    """
    return result


@client.post("/organ/exit", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_exit_organ_exit_post(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Exit
    """
    return result


@client.put("/organ/create", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_create_organ_create_put(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Create
    """
    return result


@client.patch("/organ/delete", response_map={200: schemas.ResponseOrganDeleteOrganDeletePatch, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_delete_organ_delete_patch(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseOrganDeleteOrganDeletePatch, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseOrganDeleteOrganDeletePatch:
    """Organ Delete
    """
    return result


@client.post("/organ/settings", response_map={200: schemas.AnswerOrganSetting, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings_organ_settings_post(result: schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings
    """
    return result


@client.post("/organ/settings/values", response_map={200: schemas.AnswerOrganSettingValues, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings_values_organ_settings_values_post(result: schemas.AnswerOrganSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerOrganSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings Values
    """
    return result


@client.patch("/organ/settings/redact", response_map={200: schemas.AnswerOrganSetting, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings_redact_organ_settings_redact_patch(result: schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryOrganSetting) -> schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings Redact
    """
    return result


@client.patch("/organ/settings/default", response_map={200: schemas.AnswerOrganSetting, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings_default_organ_settings_default_patch(result: schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryOrganSettingDefault) -> schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings Default
    """
    return result


@client.post("/organ/capture", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_capture_organ_capture_post(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Capture
    """
    return result


@client.patch("/organ/uprank", response_map={200: schemas.AppValidateApiOrganAnswerredactrank, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_uprank_organ_uprank_patch(result: schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int, rank: typing.Optional[int] = None) -> schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Uprank
    """
    return result


@client.patch("/organ/downrank", response_map={200: schemas.AppValidateApiOrganAnswerredactrank, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_downrank_organ_downrank_patch(result: schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int, rank: typing.Optional[int] = None) -> schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Downrank
    """
    return result


@client.post("/organ/kick", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_kick_organ_kick_post(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Kick
    """
    return result


@client.patch("/organ/titul/redact", response_map={200: schemas.AnswerRedactTitul, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_titul_redact_organ_titul_redact_patch(result: schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int, titul: str) -> schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Titul Redact
    """
    return result


@client.post("/organ/titul/delete", response_map={200: schemas.AnswerRedactTitul, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_titul_delete_organ_titul_delete_post(result: schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int) -> schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Titul Delete
    """
    return result


@client.post("/organ/give", response_map={200: schemas.AnswerOrganGive, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_give_organ_give_post(result: schemas.AnswerOrganGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: int) -> schemas.AnswerOrganGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Give
    """
    return result


@client.post("/player/question/create", response_map={200: schemas.AnswerQuestion, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_create_player_question_create_post(result: schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryQuestionCreate) -> schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Create
    """
    return result


@client.post("/player/question/update", response_map={200: schemas.AnswerQuestion, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_update_player_question_update_post(result: schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryQuestionUpdate) -> schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Update
    """
    return result


@client.patch("/player/question/delete", response_map={200: schemas.ResponseQuestionDeletePlayerQuestionDeletePatch, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_delete_player_question_delete_patch(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseQuestionDeletePlayerQuestionDeletePatch, question_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseQuestionDeletePlayerQuestionDeletePatch:
    """Question Delete
    """
    return result


@client.post("/player/question/answer", response_map={200: schemas.AnswerQuestionAnswer, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_answer_player_question_answer_post(result: schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError, question_id: int, answer_id: int) -> schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Answer
    """
    return result


@client.post("/player/question/answer/incorrect", response_map={200: schemas.AnswerQuestionAnswer, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_answer_incorrect_player_question_answer_incorrect_post(result: schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError, question_id: int) -> schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Answer Incorrect
    """
    return result


@ai_client.post('/player/question/similar', response_map={200: schemas.AnswerSimilarQuestions, **{code: schemas.BaseExceptionResponse for code in range(400, 503) if code != 422}, 422: schemas.HTTPValidationError})
async def question_similar_player_question_similar_post(result: schemas.AnswerSimilarQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, limit: int = 5, min_similarity: float = 0.3) -> schemas.AnswerSimilarQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@client.post("/player/question/search", response_map={200: schemas.AnswerQuestionSearch, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_search_player_question_search_post(result: schemas.AnswerQuestionSearch | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerQuestionSearch | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Search
    """
    return result


@client.post("/player/question/list", response_map={200: schemas.AnswerAllQuestions, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_list_player_question_list_post(result: schemas.AnswerAllQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question List
    """
    return result


@client.post("/player/question/random", response_map={200: schemas.AnswerRandomQuestion, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_random_player_question_random_post(result: schemas.AnswerRandomQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError, correct_count: typing.Optional[int] = None, incorrect_count: typing.Optional[int] = None, include: typing.Optional[list[str]] = None, exclude: typing.Optional[list[str]] = None) -> schemas.AnswerRandomQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Random
    """
    return result


@client.post("/player/question/my", response_map={200: schemas.AnswerMyQuestions, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_my_player_question_my_post(result: schemas.AnswerMyQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerMyQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question My
    """
    return result


@client.get("/player/question/author", response_map={200: schemas.AnswerQuestionAuthor, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_author_player_question_author_get(result: schemas.AnswerQuestionAuthor | schemas.BaseExceptionResponse | schemas.HTTPValidationError, question_id: int) -> schemas.AnswerQuestionAuthor | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Author
    """
    return result


@client.post("/player/question/statistics", response_map={200: schemas.AnswerQuestionStatistics, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_statistics_player_question_statistics_post(result: schemas.AnswerQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError, question_id: int) -> schemas.AnswerQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Statistics
    """
    return result


@client.post("/player/question/statistics/user", response_map={200: schemas.AnswerUserQuestionStatistics, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_user_statistics_player_question_statistics_user_post(result: schemas.AnswerUserQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerUserQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question User Statistics
    """
    return result



@client.get("/player/question/limit", response_map={200: schemas.AnswerQuestionLimit, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 430: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 440: schemas.BaseExceptionResponse, 441: schemas.BaseExceptionResponse, 442: schemas.BaseExceptionResponse, 443: schemas.BaseExceptionResponse, 444: schemas.BaseExceptionResponse, 445: schemas.BaseExceptionResponse, 446: schemas.BaseExceptionResponse, 447: schemas.BaseExceptionResponse, 448: schemas.BaseExceptionResponse, 449: schemas.BaseExceptionResponse, 450: schemas.BaseExceptionResponse, 451: schemas.BaseExceptionResponse, 452: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 478: schemas.BaseExceptionResponse, 479: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 489: schemas.BaseExceptionResponse, 490: schemas.BaseExceptionResponse, 491: schemas.BaseExceptionResponse, 492: schemas.BaseExceptionResponse, 493: schemas.BaseExceptionResponse, 494: schemas.BaseExceptionResponse, 495: schemas.BaseExceptionResponse, 496: schemas.BaseExceptionResponse, 497: schemas.BaseExceptionResponse, 498: schemas.BaseExceptionResponse, 499: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 502: schemas.BaseExceptionResponse})

async def question_limit_player_question_limit_get(result: schemas.AnswerQuestionLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerQuestionLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Limit
    """
    return result


@client.post("/item/give", response_map={200: schemas.AnswerItemChange, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_give_item_give_post(result: schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryItemChange) -> schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Give
    """
    return result


@client.post("/item/take", response_map={200: schemas.AnswerItemChange, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_take_item_take_post(result: schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryItemChange) -> schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Take
    """
    return result


@client.post("/item/transfer", response_map={200: schemas.AnswerItemChange, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_transfer_item_transfer_post(result: schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryItemTransfer) -> schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Transfer
    """
    return result


@client.post("/item/use", response_map={200: schemas.AnswerItemChange, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_use_item_use_post(result: schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryItemUse) -> schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Use
    """
    return result


@client.post("/item/inventory", response_map={200: schemas.AnswerInventory, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_inventory_item_inventory_post(result: schemas.AnswerInventory | schemas.BaseExceptionResponse | schemas.HTTPValidationError, purpose_user_id: typing.Optional[int] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, search: typing.Optional[str] = None) -> schemas.AnswerInventory | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Inventory
    """
    return result



@client.get("/item/list", response_map={200: schemas.AnswerItems, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_list_item_list_get(result: schemas.AnswerItems | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None, search: typing.Optional[str] = None) -> schemas.AnswerItems | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item List
    """
    return result



@client.get("/item/{item_id}", response_map={200: schemas.ItemInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_info_item(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo, item_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo:
    """Item Info
    """
    return result


@client.post("/item/inventory/item", response_map={200: schemas.ItemInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_inventory_info_item_inventory_item_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo:
    """Item Inventory Info
    """
    return result



@client.get("/shop/list", response_map={200: schemas.ResponseShopListShopListGet, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 503: schemas.BaseExceptionResponse})

async def shop_list_shop_list_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseShopListShopListGet) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseShopListShopListGet:
    """Shop List
    """
    return result



@client.get("/shop/pages", response_map={200: schemas.ShopOfferPage, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 503: schemas.BaseExceptionResponse})

async def shop_pages_shop_pages_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopOfferPage, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopOfferPage:
    """Shop Pages
    """
    return result



@client.get("/shop/{code}", response_map={200: schemas.ShopOffer, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 503: schemas.BaseExceptionResponse})

async def shop_offer_shop(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopOffer, code: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopOffer:
    """Shop Offer
    """
    return result



@client.get("/shop/{code}/availability", response_map={200: schemas.ShopAvailability, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 503: schemas.BaseExceptionResponse})

async def shop_availability_shop(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopAvailability, code: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopAvailability:
    """Shop Availability
    """
    return result


@client.post("/shop/{code}/buy", response_map={200: schemas.ShopPurchase, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse, 503: schemas.BaseExceptionResponse})

async def shop_buy_shop(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopPurchase, data: schemas.ShopBuy, code: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ShopPurchase:
    """Shop Buy
    """
    return result


@client.post("/promocode/exists", response_map={200: schemas.AnswerPromoCodeExists, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_exists_promocode_exists_post(result: schemas.AnswerPromoCodeExists | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryPromoCodeExists) -> schemas.AnswerPromoCodeExists | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Promocode Exists
    """
    return result


@client.put("/promocode/create", response_map={200: schemas.PromoCodeInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_create_promocode_create_put(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo, data: schemas.QueryPromoCodeCreate) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo:
    """Promocode Create
    """
    return result


@client.post("/promocode/list", response_map={200: schemas.AnswerPromoCodes, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_list_promocode_list_post(result: schemas.AnswerPromoCodes | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerPromoCodes | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Promocode List
    """
    return result


@client.post("/promocode/info", response_map={200: schemas.PromoCodeInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_info_promocode_info_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo:
    """Promocode Info
    """
    return result


@client.patch("/promocode/settings/redact", response_map={200: schemas.PromoCodeInfo, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_settings_redact_promocode_settings_redact_patch(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo, data: schemas.QueryPromoCodeSettings, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo:
    """Promocode Settings Redact
    """
    return result


@client.post("/promocode/activate", response_map={200: schemas.AnswerPromoCodeActivation, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_activate_promocode_activate_post(result: schemas.AnswerPromoCodeActivation | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryPromoCodeActivate) -> schemas.AnswerPromoCodeActivation | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Promocode Activate
    """
    return result



@client.get("/newspaper/search", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_search_newspaper_search_get(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Search
    """
    return result


@client.post("/newspaper/all", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_all_newspaper_all_post(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper All
    """
    return result


@client.post("/newspaper/list", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_list_newspaper_list_post(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper List
    """
    return result


@client.post("/newspaper/editors", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_list_where_editor_newspaper_editors_post(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper List Where Editor
    """
    return result


@client.post("/newspaper/for_subscribe", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_for_subscribe_newspaper_for_subscribe_post(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper For Subscribe
    """
    return result


@client.post("/newspaper/info", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_info_newspaper_info_post(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Info
    """
    return result


@client.post("/newspaper/info/description", response_map={200: schemas.AnswerNewsPaperInfoDescription, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_info_description_newspaper_info_description_post(result: schemas.AnswerNewsPaperInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerNewsPaperInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Info Description
    """
    return result


@client.post("/newspaper/readers", response_map={200: schemas.AnswerNewsPaperInfoReaders, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_readers_newspaper_readers_post(result: schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Readers
    """
    return result


@client.post("/newspaper/reader", response_map={200: schemas.AnswerReaderInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_reader_newspaper_reader_post(result: schemas.AnswerReaderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int, purpose_user_id: typing.Optional[int] = None) -> schemas.AnswerReaderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Reader
    """
    return result


@client.put("/newspaper/create", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_create_newspaper_create_put(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Create
    """
    return result


@client.patch("/newspaper/delete", response_map={200: schemas.ResponseNewsPaperDeleteNewspaperDeletePatch, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_delete_newspaper_delete_patch(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseNewsPaperDeleteNewspaperDeletePatch, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseNewsPaperDeleteNewspaperDeletePatch:
    """News Paper Delete
    """
    return result


@client.put("/newspaper/subscribe", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_subscribe_newspaper_subscribe_put(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Subscribe
    """
    return result


@client.patch("/newspaper/unsubscribe", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_unsubscribe_newspaper_unsubscribe_patch(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Unsubscribe
    """
    return result


@client.post("/newspaper/notify", response_map={200: schemas.AnswerNewsPaperInfoReaders, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_notify_newspaper_notify_post(result: schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Notify
    """
    return result


@client.patch("/newspaper/editor/make", response_map={200: schemas.AppValidateApiNewspaperAnswerredactrank, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_make_editor_newspaper_editor_make_patch(result: schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int, purpose_user_id: int) -> schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Make Editor
    """
    return result


@client.patch("/newspaper/editor/fire", response_map={200: schemas.AppValidateApiNewspaperAnswerredactrank, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_fire_editor_newspaper_editor_fire_patch(result: schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int, purpose_user_id: int) -> schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Fire Editor
    """
    return result


@client.post("/newspaper/capture", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_capture_newspaper_capture_post(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Capture
    """
    return result


@client.post("/newspaper/give", response_map={200: schemas.AnswerNewsPaperGive, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_give_newspaper_give_post(result: schemas.AnswerNewsPaperGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int, purpose_user_id: int) -> schemas.AnswerNewsPaperGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Give
    """
    return result


@client.post("/newspaper/settings", response_map={200: schemas.AnswerNewsPaperSetting, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings_newspaper_settings_post(result: schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings
    """
    return result


@client.post("/newspaper/settings/values", response_map={200: schemas.AnswerNewsPaperSettingValues, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings_values_newspaper_settings_values_post(result: schemas.AnswerNewsPaperSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError, id: int) -> schemas.AnswerNewsPaperSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings Values
    """
    return result


@client.patch("/newspaper/settings/redact", response_map={200: schemas.AnswerNewsPaperSetting, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings_redact_newspaper_settings_redact_patch(result: schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryNewsPaperSetting, id: int) -> schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings Redact
    """
    return result


@client.patch("/newspaper/settings/default", response_map={200: schemas.AnswerNewsPaperSetting, 403: schemas.BaseExceptionResponse, 419: schemas.BaseExceptionResponse, 420: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 427: schemas.BaseExceptionResponse, 431: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings_default_newspaper_settings_default_patch(result: schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryNewsPaperSettingDefault, id: int) -> schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings Default
    """
    return result



@client.get("/wiki/seq/search", response_map={200: schemas.AnswerSeqSearchInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def search_seq_wiki_seq_search_get(result: schemas.AnswerSeqSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerSeqSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Search Seq
    """
    return result



@client.get("/wiki/seq/all", response_map={200: schemas.AnswerAllSeqInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seqs_wiki_seq_all_get(result: schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seqs
    """
    return result



@client.get("/wiki/seq", response_map={200: schemas.AnswerSeqFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seq_wiki_seq_get(result: schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: typing.Optional[str] = None, id: typing.Optional[int] = None) -> schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seq
    """
    return result



@client.get("/wiki/path/search", response_map={200: schemas.AnswerPathSearchInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def search_path_wiki_path_search_get(result: schemas.AnswerPathSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerPathSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Search Path
    """
    return result



@client.get("/wiki/path/all", response_map={200: schemas.AnswerAllPathInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_paths_wiki_path_all_get(result: schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Paths
    """
    return result



@client.get("/wiki/path", response_map={200: schemas.AnswerPathFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_path_wiki_path_get(result: schemas.AnswerPathFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: typing.Optional[str] = None, id: typing.Optional[int] = None) -> schemas.AnswerPathFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Path
    """
    return result



@client.get("/wiki/path/seq", response_map={200: schemas.AnswerSeqFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seq_by_path_id_wiki_path_seq_get(result: schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, path_id: int, seq_number: int) -> schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seq By Path Id
    """
    return result



@client.get("/wiki/path/seqs", response_map={200: schemas.AnswerAllSeqInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seqs_by_path_id_wiki_path_seqs_get(result: schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, path_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seqs By Path Id
    """
    return result



@client.get("/wiki/ga/search", response_map={200: schemas.AnswerGASearchInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def search_ga_wiki_ga_search_get(result: schemas.AnswerGASearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerGASearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Search Ga
    """
    return result



@client.get("/wiki/ga/all", response_map={200: schemas.AnswerAllGAInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_gas_wiki_ga_all_get(result: schemas.AnswerAllGAInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllGAInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Gas
    """
    return result



@client.get("/wiki/ga", response_map={200: schemas.AnswerGAFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_ga_wiki_ga_get(result: schemas.AnswerGAFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: typing.Optional[str] = None, id: typing.Optional[int] = None) -> schemas.AnswerGAFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Ga
    """
    return result



@client.get("/wiki/ga/paths", response_map={200: schemas.AnswerAllPathInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_path_by_ga_id_wiki_ga_paths_get(result: schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, ga_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Path By Ga Id
    """
    return result



@client.get("/wiki/group/all", response_map={200: schemas.AnswerAllGroupInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_groups_wiki_group_all_get(result: schemas.AnswerAllGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Groups
    """
    return result



@client.get("/wiki/group", response_map={200: schemas.AnswerGroupInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_group_wiki_group_get(result: schemas.AnswerGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str) -> schemas.AnswerGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Group
    """
    return result



@client.get("/stats/all", response_map={200: schemas.AnswerAllStats, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def stats_all_stats_all_get(result: schemas.AnswerAllStats | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerAllStats | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Stats All
    """
    return result



@client.get("/stats/leaderboards/{kind}", response_map={200: schemas.AnswerLeaderboard, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def stats_leaderboard_stats_leaderboards(result: schemas.AnswerLeaderboard | schemas.BaseExceptionResponse | schemas.HTTPValidationError, kind: str) -> schemas.AnswerLeaderboard | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Stats Leaderboard
    """
    return result



@client.get("/logs/file/get/{category}/{file_name}", response_map={200: schemas.LogsFileGetLogsFileGet200Response, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def logs_file_get_logs_file_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.LogsFileGetLogsFileGet200Response, category: str, file_name: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.LogsFileGetLogsFileGet200Response:
    """Logs File Get
    """
    return result



@client.get("/logs/file/names", response_map={200: schemas.AnswerLogFileNames, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def logs_file_names_logs_file_names_get(result: schemas.AnswerLogFileNames | schemas.BaseExceptionResponse | schemas.HTTPValidationError, mask: typing.Optional[str] = None, type_: typing.Annotated[typing.Optional[str], clientele_api.Query(alias="type")] = None) -> schemas.AnswerLogFileNames | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Logs File Names
    """
    return result


@client.get("/llm/limit", response_map={200: schemas.AnswerLLMLimit, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 421: schemas.BaseExceptionResponse, 423: schemas.BaseExceptionResponse, 424: schemas.BaseExceptionResponse, 425: schemas.BaseExceptionResponse})
async def llm_limit_llm_limit_get(result: schemas.AnswerLLMLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerLLMLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    return result


@ai_client.post("/llm/ask", response_map={200: schemas.AnswerLLMChat, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 421: schemas.BaseExceptionResponse, 423: schemas.BaseExceptionResponse, 424: schemas.BaseExceptionResponse, 425: schemas.BaseExceptionResponse})

async def llm_ask_llm_ask_post(result: schemas.AnswerLLMChat | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryLLMAsk) -> schemas.AnswerLLMChat | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Llm Ask
    """
    return result


@ai_client.post("/llm/chat", response_map={200: schemas.AnswerLLMChat, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 421: schemas.BaseExceptionResponse, 423: schemas.BaseExceptionResponse, 424: schemas.BaseExceptionResponse, 425: schemas.BaseExceptionResponse})

async def llm_chat_llm_chat_post(result: schemas.AnswerLLMChat | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryLLMChat) -> schemas.AnswerLLMChat | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Llm Chat
    """
    return result


@ai_client.post("/llm/chat/json", response_map={200: schemas.AnswerLLMJson, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 421: schemas.BaseExceptionResponse, 423: schemas.BaseExceptionResponse, 424: schemas.BaseExceptionResponse, 425: schemas.BaseExceptionResponse})

async def llm_chat_json_llm_chat_json_post(result: schemas.AnswerLLMJson | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryLLMChat) -> schemas.AnswerLLMJson | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Llm Chat Json
    """
    return result


@ai_client.post("/llm/chat/stream", response_map={200: schemas.LlmChatStreamLlmChatStreamPost200Response, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 421: schemas.BaseExceptionResponse, 423: schemas.BaseExceptionResponse, 424: schemas.BaseExceptionResponse, 425: schemas.BaseExceptionResponse})

async def llm_chat_stream_llm_chat_stream_post(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.LlmChatStreamLlmChatStreamPost200Response, data: schemas.QueryLLMChat) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.LlmChatStreamLlmChatStreamPost200Response:
    """Llm Chat Stream
    """
    return result



@client.get("/llm/models", response_map={200: schemas.AnswerLLMModels, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 421: schemas.BaseExceptionResponse, 423: schemas.BaseExceptionResponse, 424: schemas.BaseExceptionResponse, 425: schemas.BaseExceptionResponse})

async def llm_models_llm_models_get(result: schemas.AnswerLLMModels | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerLLMModels | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Llm Models
    """
    return result



@client.get("/", response_map={200: schemas.AnswerMain, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def main_endpoint(result: schemas.AnswerMain | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerMain | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Main Endpoint
    """
    return result


@client.get('/beyonder/upseq/preview', response_map={200: schemas.PromotionPreview, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 430: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})
async def beyonder_promotion_preview(result: schemas.PromotionPreview | schemas.BaseExceptionResponse | schemas.HTTPValidationError, path_name: str | None = None, seq: int | None = None):
    return result


@client.get("/stats/beyonders/{sequence}", response_map={200: schemas.AnswerSequenceBeyonders, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 475: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})
async def stats_sequence_beyonders(
    result: schemas.AnswerSequenceBeyonders | schemas.BaseExceptionResponse,
    sequence: int,
    page: int = 0,
    per_page: int = 5,
) -> schemas.AnswerSequenceBeyonders | schemas.BaseExceptionResponse:
    return result
