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


@client.post('/info', response_parser=parse_png)
async def render_player_info(result: bytes, data: schemas.InfoCardBody) -> bytes:
    return result
