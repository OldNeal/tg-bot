from __future__ import annotations

import typing

from clientele import api as clientele_api
from . import config, schemas

client = clientele_api.APIClient(config=config.Config())



@client.get("/settings", response_map={200: schemas.AnswerSettingsMetadata, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def settings_metadata(result: schemas.AnswerSettingsMetadata | schemas.BaseExceptionResponse) -> schemas.AnswerSettingsMetadata | schemas.BaseExceptionResponse:
    """Справка по всем настройкам
    """
    return result



@client.get("/settings/types", response_map={200: schemas.AnswerSettingTypes, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_types(result: schemas.AnswerSettingTypes | schemas.BaseExceptionResponse) -> schemas.AnswerSettingTypes | schemas.BaseExceptionResponse:
    """Список типов настроек
    """
    return result



@client.get("/settings/groups", response_map={200: schemas.AnswerSettingGroups, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_groups(result: schemas.AnswerSettingGroups | schemas.BaseExceptionResponse) -> schemas.AnswerSettingGroups | schemas.BaseExceptionResponse:
    """Список групп настроек
    """
    return result



@client.get("/settings/type", response_map={200: schemas.AnswerSettingTypeMetadata, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_type_metadata(result: schemas.AnswerSettingTypeMetadata | schemas.BaseExceptionResponse, type_: typing.Annotated[str, clientele_api.Query(alias="type")]) -> schemas.AnswerSettingTypeMetadata | schemas.BaseExceptionResponse:
    """Справка по типу настроек
    """
    return result



@client.get("/settings/name", response_map={200: schemas.SettingParametrMetadata, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_name(result: schemas.BaseExceptionResponse | schemas.SettingParametrMetadata, type_: typing.Annotated[str, clientele_api.Query(alias="type")], tag: str) -> schemas.BaseExceptionResponse | schemas.SettingParametrMetadata:
    """Справка по параметру настройки
    """
    return result



@client.get("/settings/group", response_map={200: schemas.AnswerSettingGroupMetadata, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def setting_group_metadata(result: schemas.AnswerSettingGroupMetadata | schemas.BaseExceptionResponse, tag: str) -> schemas.AnswerSettingGroupMetadata | schemas.BaseExceptionResponse:
    """Справка по группе настроек
    """
    return result



@client.get("/info", response_map={200: schemas.AnswerBaseInfo, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_info(result: schemas.AnswerBaseInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: int) -> schemas.AnswerBaseInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Info
    """
    return result


@client.put("/user/update", response_map={200: schemas.AnswerUserBody, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_new(result: schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryUserUpdate) -> schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User New
    """
    return result



@client.get("/user", response_map={200: schemas.AnswerUserBody, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_telegram(result: schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: typing.Optional[int] = None, tg_id: typing.Optional[int] = None) -> schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Telegram
    """
    return result



@client.get("/user/search", response_map={200: schemas.AnswerUsersBody, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_search(result: schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: typing.Optional[int] = None, tg_id: typing.Optional[int] = None, username: typing.Optional[str] = None, name: typing.Optional[str] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Search
    """
    return result



@client.get("/user/list", response_map={200: schemas.AnswerUsersBody, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_list(result: schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerUsersBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User List
    """
    return result


@client.patch("/user/delete", response_map={200: schemas.AnswerUserBody, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_delete(result: schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int) -> schemas.AnswerUserBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Delete
    """
    return result


@client.put("/chat/update", response_map={200: schemas.AnswerChatBody, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_update(result: schemas.AnswerChatBody | schemas.BaseExceptionResponse, data: schemas.QueryChatUpdate) -> schemas.AnswerChatBody | schemas.BaseExceptionResponse:
    """Chat Update
    """
    return result



@client.get("/chat", response_map={200: schemas.AnswerChatBody, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_telegram(result: schemas.AnswerChatBody | schemas.BaseExceptionResponse, tg_id: typing.Optional[int] = None) -> schemas.AnswerChatBody | schemas.BaseExceptionResponse:
    """Chat Telegram
    """
    return result



@client.delete("/chat", response_map={200: schemas.AnswerChatBody, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_delete(result: schemas.AnswerChatBody | schemas.BaseExceptionResponse, tg_id: typing.Optional[int] = None) -> schemas.AnswerChatBody | schemas.BaseExceptionResponse:
    """Удалить сохранённые данные чата
    """
    return result


@client.post("/chat/settings", response_map={200: schemas.AnswerChatSetting, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings(result: schemas.AnswerChatSetting | schemas.BaseExceptionResponse) -> schemas.AnswerChatSetting | schemas.BaseExceptionResponse:
    """Chat Settings
    """
    return result


@client.post("/chat/settings/values", response_map={200: schemas.AnswerChatSettingValues, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings_values(result: schemas.AnswerChatSettingValues | schemas.BaseExceptionResponse) -> schemas.AnswerChatSettingValues | schemas.BaseExceptionResponse:
    """Chat Settings Values
    """
    return result


@client.patch("/chat/settings/redact", response_map={200: schemas.AnswerChatSetting, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings_redact(result: schemas.AnswerChatSetting | schemas.BaseExceptionResponse, data: schemas.QueryChatSetting) -> schemas.AnswerChatSetting | schemas.BaseExceptionResponse:
    """Chat Settings Redact
    """
    return result


@client.patch("/chat/settings/default", response_map={200: schemas.AnswerChatSetting, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 404: schemas.BaseExceptionResponse, 422: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def chat_settings_default(result: schemas.AnswerChatSetting | schemas.BaseExceptionResponse, data: schemas.QueryChatSettingDefault) -> schemas.AnswerChatSetting | schemas.BaseExceptionResponse:
    """Chat Settings Default
    """
    return result


@client.post("/user/settings", response_map={200: schemas.AnswerUserSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings(result: schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings
    """
    return result


@client.post("/user/settings/values", response_map={200: schemas.AnswerUserSettingValues, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings_values(result: schemas.AnswerUserSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerUserSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings Values
    """
    return result


@client.patch("/user/settings/redact", response_map={200: schemas.AnswerUserSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings_redact(result: schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryUserSetting) -> schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings Redact
    """
    return result


@client.patch("/user/settings/default", response_map={200: schemas.AnswerUserSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def user_settings_default(result: schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryUserSettingDefault) -> schemas.AnswerUserSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """User Settings Default
    """
    return result


@client.patch("/activity", response_map={200: schemas.AnswerActivityPoints, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points(result: schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, message_count: typing.Optional[int] = None) -> schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points
    """
    return result



@client.get("/activity/points", response_map={200: schemas.AnswerActivityPoints, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_count(result: schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: int) -> schemas.AnswerActivityPoints | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Count
    """
    return result



@client.get("/activity/limit", response_map={200: schemas.AnswerActivityPointsLimit, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_limit(result: schemas.AnswerActivityPointsLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: int) -> schemas.AnswerActivityPointsLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Limit
    """
    return result


@client.patch("/activity/limit/reset", response_map={200: schemas.AnswerActivityPointsLimitReset, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_limit_reset(result: schemas.AnswerActivityPointsLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int) -> schemas.AnswerActivityPointsLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Limit Reset
    """
    return result


@client.patch("/activity/limit/reset/global", response_map={200: schemas.AnswerActivityPointsGlobalLimitReset, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def activity_points_limit_reset_global(result: schemas.AnswerActivityPointsGlobalLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerActivityPointsGlobalLimitReset | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Activity Points Limit Reset Global
    """
    return result



@client.get("/beyonder/info", response_map={200: schemas.AnswerBeyonderInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_info(result: schemas.AnswerBeyonderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: int) -> schemas.AnswerBeyonderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Info
    """
    return result


@client.put("/beyonder/drink", response_map={200: schemas.AnswerRedactSeq, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_drink(result: schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: typing.Optional[int] = None, path_name: typing.Optional[str] = None, path_id: typing.Optional[int] = None, seq: typing.Optional[int] = None) -> schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Drink
    """
    return result


@client.patch("/beyonder/upseq", response_map={200: schemas.AnswerRedactSeq, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_upseq(result: schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: typing.Optional[int] = None, path_name: typing.Optional[str] = None, seq: typing.Optional[int] = None) -> schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Upseq
    """
    return result


@client.patch("/beyonder/downseq", response_map={200: schemas.AnswerRedactSeq, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_dowseq(result: schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: typing.Optional[int] = None, path_name: typing.Optional[str] = None, seq: typing.Optional[int] = None) -> schemas.AnswerRedactSeq | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Dowseq
    """
    return result



@client.get("/beyonder/sistem/info", response_map={200: schemas.AnswerBeyonderSistemInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_sistem_info(result: schemas.AnswerBeyonderSistemInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerBeyonderSistemInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Sistem Info
    """
    return result



@client.get("/beyonder/time/info", response_map={200: schemas.AnswerTimeInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_time_info(result: schemas.AnswerTimeInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: int, to_raise: typing.Optional[bool] = None) -> schemas.AnswerTimeInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Time Info
    """
    return result


@client.patch("/beyonder/time/replace", response_map={200: schemas.AnswerTimeReplace, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_time_replace(result: schemas.AnswerTimeReplace | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, date: str, user_id: typing.Optional[int] = None) -> schemas.AnswerTimeReplace | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Time Replace
    """
    return result


@client.patch("/beyonder/time/redact", response_map={200: schemas.AnswerTimeRedact, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_time_redact(result: schemas.AnswerTimeRedact | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, seconds: float, operator: str, user_id: typing.Optional[int] = None) -> schemas.AnswerTimeRedact | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Time Redact
    """
    return result


@client.post("/beyonder/kill", response_map={200: schemas.AnswerBody, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_kill(result: schemas.AnswerBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: typing.Optional[int] = None) -> schemas.AnswerBody | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Kill
    """
    return result


@client.post("/beyonder/method_action/study", response_map={200: schemas.AnswerStudyMethodAction, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_study_method_action(result: schemas.AnswerStudyMethodAction | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, points: int) -> schemas.AnswerStudyMethodAction | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder Study Method Action
    """
    return result



@client.get("/beyonder/list", response_map={200: schemas.AnswerBeyonderList, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def beyonder_list(result: schemas.AnswerBeyonderList | schemas.BaseExceptionResponse | schemas.HTTPValidationError, path_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerBeyonderList | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Beyonder List
    """
    return result


@client.post("/organ/member", response_map={200: schemas.AnswerMemberInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_member(result: schemas.AnswerMemberInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: typing.Optional[int] = None) -> schemas.AnswerMemberInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Member
    """
    return result



@client.get("/organ/search", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_search(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Search
    """
    return result


@client.post("/organ/info", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_info(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: typing.Optional[int] = None, member_user_id: typing.Optional[int] = None) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Info
    """
    return result


@client.post("/organ/info/members", response_map={200: schemas.AnswerOrganInfoMembers, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_info_members(result: schemas.AnswerOrganInfoMembers | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: typing.Optional[int] = None, member_user_id: typing.Optional[int] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerOrganInfoMembers | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Info Members
    """
    return result


@client.post("/organ/info/description", response_map={200: schemas.AnswerOrganInfoDescription, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_info_description(result: schemas.AnswerOrganInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: typing.Optional[int] = None, member_user_id: typing.Optional[int] = None) -> schemas.AnswerOrganInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Info Description
    """
    return result



@client.get("/organ/list", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_list(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ List
    """
    return result



@client.get("/organ/top/members", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_top_members(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Top Members
    """
    return result



@client.get("/organ/top/days", response_map={200: schemas.AnswerAllOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_top_days(result: schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Top Days
    """
    return result


@client.put("/organ/login", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_login(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Login
    """
    return result


@client.post("/organ/exit", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_exit(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Exit
    """
    return result


@client.put("/organ/create", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_create(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, name: str) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Create
    """
    return result


@client.patch("/organ/delete", response_map={200: schemas.ResponseOrganDeleteOrganDeletePatch, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_delete(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseOrganDeleteOrganDeletePatch, data: schemas.QueryBody, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseOrganDeleteOrganDeletePatch:
    """Organ Delete
    """
    return result


@client.post("/organ/settings", response_map={200: schemas.AnswerOrganSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings(result: schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings
    """
    return result


@client.post("/organ/settings/values", response_map={200: schemas.AnswerOrganSettingValues, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings_values(result: schemas.AnswerOrganSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerOrganSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings Values
    """
    return result


@client.patch("/organ/settings/redact", response_map={200: schemas.AnswerOrganSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings_redact(result: schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryOrganSetting) -> schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings Redact
    """
    return result


@client.patch("/organ/settings/default", response_map={200: schemas.AnswerOrganSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_settings_default(result: schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryOrganSettingDefault) -> schemas.AnswerOrganSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Settings Default
    """
    return result


@client.post("/organ/capture", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_capture(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Capture
    """
    return result


@client.patch("/organ/uprank", response_map={200: schemas.AppValidateApiOrganAnswerredactrank, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_uprank(result: schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int, rank: typing.Optional[int] = None) -> schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Uprank
    """
    return result


@client.patch("/organ/downrank", response_map={200: schemas.AppValidateApiOrganAnswerredactrank, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_downrank(result: schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int, rank: typing.Optional[int] = None) -> schemas.AppValidateApiOrganAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Downrank
    """
    return result


@client.post("/organ/kick", response_map={200: schemas.AnswerOrganInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_kick(result: schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int) -> schemas.AnswerOrganInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Kick
    """
    return result


@client.patch("/organ/titul/redact", response_map={200: schemas.AnswerRedactTitul, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_titul_redact(result: schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int, titul: str) -> schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Titul Redact
    """
    return result


@client.post("/organ/titul/delete", response_map={200: schemas.AnswerRedactTitul, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_titul_delete(result: schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int) -> schemas.AnswerRedactTitul | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Titul Delete
    """
    return result


@client.post("/organ/give", response_map={200: schemas.AnswerOrganGive, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def organ_give(result: schemas.AnswerOrganGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: int) -> schemas.AnswerOrganGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Organ Give
    """
    return result


@client.post("/player/question/create", response_map={200: schemas.AnswerQuestion, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_create(result: schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryQuestionCreate) -> schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Create
    """
    return result


@client.post("/player/question/update", response_map={200: schemas.AnswerQuestion, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_update(result: schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryQuestionUpdate) -> schemas.AnswerQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Update
    """
    return result


@client.patch("/player/question/delete", response_map={200: schemas.ResponseQuestionDeletePlayerQuestionDeletePatch, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_delete(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseQuestionDeletePlayerQuestionDeletePatch, data: schemas.QueryBody, question_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseQuestionDeletePlayerQuestionDeletePatch:
    """Question Delete
    """
    return result


@client.post("/player/question/answer", response_map={200: schemas.AnswerQuestionAnswer, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_answer(result: schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, question_id: int, answer_id: int) -> schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Answer
    """
    return result


@client.post("/player/question/answer/incorrect", response_map={200: schemas.AnswerQuestionAnswer, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_answer_incorrect(result: schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, question_id: int) -> schemas.AnswerQuestionAnswer | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Answer Incorrect
    """
    return result


@client.post("/player/question/search", response_map={200: schemas.AnswerQuestionSearch, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_search(result: schemas.AnswerQuestionSearch | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerQuestionSearch | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Search
    """
    return result


@client.post("/player/question/list", response_map={200: schemas.AnswerAllQuestions, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_list(result: schemas.AnswerAllQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question List
    """
    return result


@client.post("/player/question/random", response_map={200: schemas.AnswerRandomQuestion, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_random(result: schemas.AnswerRandomQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, correct_count: typing.Optional[int] = None, incorrect_count: typing.Optional[int] = None, difficulty: typing.Optional[int] = None, min_difficulty: typing.Optional[int] = None, max_difficulty: typing.Optional[int] = None, tag: typing.Optional[str] = None) -> schemas.AnswerRandomQuestion | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Random
    """
    return result


@client.post("/player/question/my", response_map={200: schemas.AnswerMyQuestions, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_my(result: schemas.AnswerMyQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerMyQuestions | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question My
    """
    return result


@client.post("/player/question/statistics", response_map={200: schemas.AnswerQuestionStatistics, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_statistics(result: schemas.AnswerQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, question_id: int) -> schemas.AnswerQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Statistics
    """
    return result


@client.post("/player/question/statistics/user", response_map={200: schemas.AnswerUserQuestionStatistics, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_user_statistics(result: schemas.AnswerUserQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody) -> schemas.AnswerUserQuestionStatistics | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question User Statistics
    """
    return result



@client.get("/player/question/limit", response_map={200: schemas.AnswerQuestionLimit, 403: schemas.BaseExceptionResponse, 409: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 429: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 435: schemas.BaseExceptionResponse, 436: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 439: schemas.BaseExceptionResponse, 453: schemas.BaseExceptionResponse, 454: schemas.BaseExceptionResponse, 455: schemas.BaseExceptionResponse, 456: schemas.BaseExceptionResponse, 457: schemas.BaseExceptionResponse, 458: schemas.BaseExceptionResponse, 459: schemas.BaseExceptionResponse, 460: schemas.BaseExceptionResponse, 461: schemas.BaseExceptionResponse, 462: schemas.BaseExceptionResponse, 463: schemas.BaseExceptionResponse, 464: schemas.BaseExceptionResponse, 465: schemas.BaseExceptionResponse, 466: schemas.BaseExceptionResponse, 467: schemas.BaseExceptionResponse, 468: schemas.BaseExceptionResponse, 469: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 471: schemas.BaseExceptionResponse, 472: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 476: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def question_limit(result: schemas.AnswerQuestionLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError, user_id: int) -> schemas.AnswerQuestionLimit | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Question Limit
    """
    return result


@client.post("/item/give", response_map={200: schemas.AnswerItemChange, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_give(result: schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryItemChange) -> schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Give
    """
    return result


@client.post("/item/take", response_map={200: schemas.AnswerItemChange, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_take(result: schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryItemChange) -> schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Take
    """
    return result


@client.post("/item/transfer", response_map={200: schemas.AnswerItemChange, 400: schemas.BaseExceptionResponse, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 437: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_transfer(result: schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryItemTransfer) -> schemas.AnswerItemChange | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Transfer
    """
    return result


@client.post("/item/inventory", response_map={200: schemas.AnswerInventory, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_inventory(result: schemas.AnswerInventory | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, user_id: typing.Optional[int] = None, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerInventory | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item Inventory
    """
    return result



@client.get("/item/list", response_map={200: schemas.AnswerItems, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_list(result: schemas.AnswerItems | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerItems | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Item List
    """
    return result



@client.get("/item/{item_id}", response_map={200: schemas.ItemInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_info(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo, item_id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo:
    """Item Info
    """
    return result


@client.post("/item/inventory/item", response_map={200: schemas.ItemInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def item_inventory_info(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo, data: schemas.QueryBody, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ItemInfo:
    """Item Inventory Info
    """
    return result


@client.post("/promocode/exists", response_map={200: schemas.AnswerPromoCodeExists, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_exists(result: schemas.AnswerPromoCodeExists | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryPromoCodeExists) -> schemas.AnswerPromoCodeExists | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Promocode Exists
    """
    return result


@client.put("/promocode/create", response_map={200: schemas.PromoCodeInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_create(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo, data: schemas.QueryPromoCodeCreate) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo:
    """Promocode Create
    """
    return result


@client.post("/promocode/list", response_map={200: schemas.AnswerPromoCodes, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_list(result: schemas.AnswerPromoCodes | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerPromoCodes | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Promocode List
    """
    return result


@client.post("/promocode/info", response_map={200: schemas.PromoCodeInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_info(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo, data: schemas.QueryBody, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo:
    """Promocode Info
    """
    return result


@client.patch("/promocode/settings/redact", response_map={200: schemas.PromoCodeInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_settings_redact(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo, data: schemas.QueryPromoCodeSettings, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.PromoCodeInfo:
    """Promocode Settings Redact
    """
    return result


@client.post("/promocode/activate", response_map={200: schemas.AnswerPromoCodeActivation, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 438: schemas.BaseExceptionResponse, 481: schemas.BaseExceptionResponse, 482: schemas.BaseExceptionResponse, 483: schemas.BaseExceptionResponse, 484: schemas.BaseExceptionResponse, 485: schemas.BaseExceptionResponse, 486: schemas.BaseExceptionResponse, 487: schemas.BaseExceptionResponse, 488: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def promocode_activate(result: schemas.AnswerPromoCodeActivation | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryPromoCodeActivate) -> schemas.AnswerPromoCodeActivation | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Promocode Activate
    """
    return result



@client.get("/newspaper/search", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_search(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Search
    """
    return result


@client.post("/newspaper/all", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_all(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper All
    """
    return result


@client.post("/newspaper/list", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_list(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper List
    """
    return result


@client.post("/newspaper/editors", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_list_where_editor(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper List Where Editor
    """
    return result


@client.post("/newspaper/for_subscribe", response_map={200: schemas.AnswerAllNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_for_subscribe(result: schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper For Subscribe
    """
    return result


@client.post("/newspaper/info", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_info(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Info
    """
    return result


@client.post("/newspaper/info/description", response_map={200: schemas.AnswerNewsPaperInfoDescription, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_info_description(result: schemas.AnswerNewsPaperInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerNewsPaperInfoDescription | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Info Description
    """
    return result


@client.post("/newspaper/readers", response_map={200: schemas.AnswerNewsPaperInfoReaders, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_readers(result: schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Readers
    """
    return result


@client.post("/newspaper/reader", response_map={200: schemas.AnswerReaderInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_reader(result: schemas.AnswerReaderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int, user_id: typing.Optional[int] = None) -> schemas.AnswerReaderInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Reader
    """
    return result


@client.put("/newspaper/create", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_create(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, name: str) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Create
    """
    return result


@client.patch("/newspaper/delete", response_map={200: schemas.ResponseNewsPaperDeleteNewspaperDeletePatch, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_delete(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseNewsPaperDeleteNewspaperDeletePatch, data: schemas.QueryBody, id: int) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.ResponseNewsPaperDeleteNewspaperDeletePatch:
    """News Paper Delete
    """
    return result


@client.put("/newspaper/subscribe", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_subscribe(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Subscribe
    """
    return result


@client.patch("/newspaper/unsubscribe", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_unsubscribe(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Unsubscribe
    """
    return result


@client.post("/newspaper/notify", response_map={200: schemas.AnswerNewsPaperInfoReaders, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_notify(result: schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerNewsPaperInfoReaders | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Notify
    """
    return result


@client.patch("/newspaper/editor/make", response_map={200: schemas.AppValidateApiNewspaperAnswerredactrank, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_make_editor(result: schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int, user_id: int) -> schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Make Editor
    """
    return result


@client.patch("/newspaper/editor/fire", response_map={200: schemas.AppValidateApiNewspaperAnswerredactrank, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_fire_editor(result: schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int, user_id: int) -> schemas.AppValidateApiNewspaperAnswerredactrank | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Fire Editor
    """
    return result


@client.post("/newspaper/capture", response_map={200: schemas.AnswerNewsPaperInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_capture(result: schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerNewsPaperInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Capture
    """
    return result


@client.post("/newspaper/give", response_map={200: schemas.AnswerNewsPaperGive, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_give(result: schemas.AnswerNewsPaperGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int, user_id: int) -> schemas.AnswerNewsPaperGive | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Give
    """
    return result


@client.post("/newspaper/settings", response_map={200: schemas.AnswerNewsPaperSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings(result: schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings
    """
    return result


@client.post("/newspaper/settings/values", response_map={200: schemas.AnswerNewsPaperSettingValues, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings_values(result: schemas.AnswerNewsPaperSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryBody, id: int) -> schemas.AnswerNewsPaperSettingValues | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings Values
    """
    return result


@client.patch("/newspaper/settings/redact", response_map={200: schemas.AnswerNewsPaperSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings_redact(result: schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryNewsPaperSetting, id: int) -> schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings Redact
    """
    return result


@client.patch("/newspaper/settings/default", response_map={200: schemas.AnswerNewsPaperSetting, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 470: schemas.BaseExceptionResponse, 473: schemas.BaseExceptionResponse, 474: schemas.BaseExceptionResponse, 477: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def news_paper_settings_default(result: schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError, data: schemas.QueryNewsPaperSettingDefault, id: int) -> schemas.AnswerNewsPaperSetting | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """News Paper Settings Default
    """
    return result



@client.get("/wiki/seq/search", response_map={200: schemas.AnswerSeqSearchInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def search_seq(result: schemas.AnswerSeqSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerSeqSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Search Seq
    """
    return result



@client.get("/wiki/seq/all", response_map={200: schemas.AnswerAllSeqInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seqs(result: schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seqs
    """
    return result



@client.get("/wiki/seq", response_map={200: schemas.AnswerSeqFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seq(result: schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: typing.Optional[str] = None, id: typing.Optional[int] = None) -> schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seq
    """
    return result



@client.get("/wiki/path/search", response_map={200: schemas.AnswerPathSearchInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def search_path(result: schemas.AnswerPathSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerPathSearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Search Path
    """
    return result



@client.get("/wiki/path/all", response_map={200: schemas.AnswerAllPathInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_paths(result: schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Paths
    """
    return result



@client.get("/wiki/path", response_map={200: schemas.AnswerPathFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_path(result: schemas.AnswerPathFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: typing.Optional[str] = None, id: typing.Optional[int] = None) -> schemas.AnswerPathFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Path
    """
    return result



@client.get("/wiki/path/seq", response_map={200: schemas.AnswerSeqFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seq_by_path_id(result: schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, path_id: int, seq_number: int) -> schemas.AnswerSeqFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seq By Path Id
    """
    return result



@client.get("/wiki/path/seqs", response_map={200: schemas.AnswerAllSeqInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_seqs_by_path_id(result: schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, path_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllSeqInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Seqs By Path Id
    """
    return result



@client.get("/wiki/ga/search", response_map={200: schemas.AnswerGASearchInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def search_ga(result: schemas.AnswerGASearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, value: str, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerGASearchInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Search Ga
    """
    return result



@client.get("/wiki/ga/all", response_map={200: schemas.AnswerAllGAInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_gas(result: schemas.AnswerAllGAInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllGAInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Gas
    """
    return result



@client.get("/wiki/ga", response_map={200: schemas.AnswerGAFullInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_ga(result: schemas.AnswerGAFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: typing.Optional[str] = None, id: typing.Optional[int] = None) -> schemas.AnswerGAFullInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Ga
    """
    return result



@client.get("/wiki/ga/paths", response_map={200: schemas.AnswerAllPathInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_path_by_ga_id(result: schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, ga_id: int, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllPathInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Path By Ga Id
    """
    return result



@client.get("/wiki/group/all", response_map={200: schemas.AnswerAllGroupInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_groups(result: schemas.AnswerAllGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, page: typing.Optional[int] = None, per_page: typing.Optional[int] = None) -> schemas.AnswerAllGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Groups
    """
    return result



@client.get("/wiki/group", response_map={200: schemas.AnswerGroupInfo, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 433: schemas.BaseExceptionResponse, 434: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def get_group(result: schemas.AnswerGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError, name: str) -> schemas.AnswerGroupInfo | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Get Group
    """
    return result



@client.get("/stats/all", response_map={200: schemas.AnswerAllStats, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def stats_all(result: schemas.AnswerAllStats | schemas.BaseExceptionResponse | schemas.HTTPValidationError) -> schemas.AnswerAllStats | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Stats All
    """
    return result



@client.get("/logs/file/get/{category}/{file_name}", response_map={200: schemas.LogsFileGet200Response, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def logs_file_get(result: schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.LogsFileGet200Response, category: str, file_name: str) -> schemas.BaseExceptionResponse | schemas.HTTPValidationError | schemas.LogsFileGet200Response:
    """Logs File Get
    """
    return result



@client.get("/logs/file/names", response_map={200: schemas.AnswerLogFileNames, 403: schemas.BaseExceptionResponse, 422: schemas.HTTPValidationError, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def logs_file_names(result: schemas.AnswerLogFileNames | schemas.BaseExceptionResponse | schemas.HTTPValidationError, mask: typing.Optional[str] = None, type_: typing.Annotated[typing.Optional[str], clientele_api.Query(alias="type")] = None) -> schemas.AnswerLogFileNames | schemas.BaseExceptionResponse | schemas.HTTPValidationError:
    """Logs File Names
    """
    return result



@client.get("/", response_map={200: schemas.AnswerMain, 403: schemas.BaseExceptionResponse, 432: schemas.BaseExceptionResponse, 500: schemas.BaseExceptionResponse})

async def main(result: schemas.AnswerMain | schemas.BaseExceptionResponse) -> schemas.AnswerMain | schemas.BaseExceptionResponse:
    """Main
    """
    return result