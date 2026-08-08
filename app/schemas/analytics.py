"""Analytics schemas."""

from pydantic import BaseModel


class AnalyticsItem(BaseModel):
    metric_name: str
    metric_value: int
