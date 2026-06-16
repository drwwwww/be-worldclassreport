from pydantic import BaseModel
from typing import Literal


class CreateReportRequest(BaseModel):
    customerName: str
    contractId: str
    customerEmail: str
    reportType: Literal["service_performance", "compliance", "assets"] = "service_performance"


class CreateReportResponse(BaseModel):
    reportId: str
    reportUrl: str
    customerName: str
    contractId: str
