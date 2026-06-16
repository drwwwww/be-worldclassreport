from pydantic import BaseModel
from typing import Any, Literal


class ReportMeta(BaseModel):
    reportId: str
    title: str
    customerName: str
    contractId: str
    contractTier: str
    generatedAt: str


class PresentationConfig(BaseModel):
    recommendedChart: Literal["bar", "line", "table"]
    supportedCharts: list[str]
    xAxisKey: str
    yAxisKeys: list[str]


class FieldSchema(BaseModel):
    type: Literal["date", "currency", "percent", "number", "string", "hours"]
    label: str


class KpiMetric(BaseModel):
    label: str
    value: str
    mom: str
    momDirection: Literal["up", "down", "flat"]
    yoy: str
    yoyDirection: Literal["up", "down", "flat"]
    target: str
    targetStatus: Literal["on_track", "below", "above"]
    insights: int
    unit: str


class AtRiskAsset(BaseModel):
    id: str
    name: str
    assetType: str
    criticality: Literal["Tier 1", "Tier 2", "Tier 3"]
    riskScore: int
    signals: list[str]  # hex color codes
    recommendation: str
    savingsEstimate: str


class UniversalContract(BaseModel):
    meta: ReportMeta
    kpis: list[KpiMetric]
    presentation: PresentationConfig
    schema_: dict[str, FieldSchema]
    data: list[dict[str, Any]]
    atRiskAssets: list[AtRiskAsset]

    class Config:
        populate_by_name = True
