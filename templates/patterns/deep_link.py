from app.tg.deep.base import BaseDeep


class FeatureDeep(BaseDeep, prefix='feature'):
    record_id: int


def record_url(record_id: int) -> str:
    return FeatureDeep(record_id=record_id).url()
