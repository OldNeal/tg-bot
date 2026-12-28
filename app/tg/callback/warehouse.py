from pydantic import Field

from app.tg.callback.base import BaseCall


class WarehouseCall(BaseCall, prefix='ow', full_name='organ_warehouse'):
    action: str
    organ_id: int = Field(gt=0)
    warehouse_id: int = Field(default=0, ge=0)
    value: int = Field(default=0, ge=0)
    page: int = Field(default=0, ge=0)
    target: int = Field(default=0, ge=0)
