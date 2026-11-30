from app.logging.base import botlog


def log_feature_update(record_id: int, request_id: str | None) -> None:
    botlog.logger.info(
        'Запись модуля обновлена',
        feature='feature',
        record_id=record_id,
        request_id=request_id,
    )
