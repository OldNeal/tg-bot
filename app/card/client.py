import json

from clientele import api as clientele_api
from clientele.http.response import Response

from . import config, schemas

client = clientele_api.APIClient(config=config.Config())


class CardRenderError(Exception):
    """Card API не вернул изображение профиля."""


def parse_png(response: Response) -> bytes:
    media_type = response.headers.get('content-type', '').partition(';')[0].lower()
    if response.status_code != 200 or media_type != 'image/png' or not response.content.startswith(b'\x89PNG\r\n\x1a\n'):
        raise CardRenderError(f'Invalid Card API response: {response.status_code} {media_type}')
    return response.content


async def render_player_info(data: schemas.InfoCardBody, avatar: bytes | None = None) -> bytes:
    url = f"{client.config.base_url.rstrip('/')}/info"
    backend = client.config.http_backend
    fields = data.model_dump(mode='json', exclude_none=True)
    if not avatar:
        response = await backend.send_async_request('POST', url, json=fields)
    else:
        if 'achievements' in fields:
            fields['achievements'] = json.dumps(fields['achievements'], ensure_ascii=False)
        response = await backend.send_async_request(
            'POST', url, data=fields, files={'avatar': ('avatar.jpg', avatar, 'image/jpeg')},
        )
    return parse_png(response)
