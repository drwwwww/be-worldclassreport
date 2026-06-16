"""
Orchestrator service.
Merges data from multiple sources (Salesforce, SAP, etc.) into the
Universal Contract format consumed by the frontend.

TODO: Add real source integrations here — replace mock_data imports with
live SDK clients (simple_salesforce, pyrfc, SAP OData requests, etc.).
"""

from datetime import datetime, timezone

from mock_data.salesforce_data import (
    fetch_contract_data,
    fetch_kpi_metrics,
    fetch_trend_series,
)
from mock_data.sap_data import fetch_at_risk_assets


def build_report(
    report_id: str,
    customer_name: str,
    contract_id: str,
    report_type: str = "service_performance",
    visible_kpis: list[str] | None = None,
    label_overrides: dict[str, str] | None = None,
) -> dict:
    """
    Orchestrate data from all sources and return the Universal Contract dict.
    report_type controls which data sources are queried and what data is returned:
      - service_performance: all data (KPIs + trend + assets)
      - compliance:          compliance KPIs + trend only (no assets)
      - assets:              SAP assets only (no KPIs, no trend)
    visible_kpis: if set, only these KPI labels are included (FSM visibility toggle).
    label_overrides: maps original label → display label (FSM rename).
    This is the single function to extend when adding real data sources.
    """

    # --- Source 1: Salesforce contract info (always needed for meta) ---
    contract = fetch_contract_data(contract_id, customer_name)

    # --- Branch by report type ---
    if report_type == "compliance":
        raw_kpis = fetch_kpi_metrics()
        # Compliance report: PM, Reactive, Remote only — drop CSAT (relationship metric)
        compliance_labels = {"PM Compliance", "Reactive Compliance", "Remote Compliance"}
        kpis = [k for k in raw_kpis if k["label"] in compliance_labels]
        trend = fetch_trend_series()
        at_risk_assets = []

    elif report_type == "assets":
        # Assets report: SAP data only — no KPIs, no trend chart
        kpis = []
        trend = {
            "presentation": {},
            "schema": {},
            "data": [],
        }
        at_risk_assets = fetch_at_risk_assets()

    else:
        # service_performance (default): full data from all sources
        kpis = fetch_kpi_metrics()
        trend = fetch_trend_series()
        at_risk_assets = fetch_at_risk_assets()

    # --- Apply FSM customizations (visibility filter + label overrides) ---
    if visible_kpis is not None:
        kpis = [k for k in kpis if k["label"] in visible_kpis]

    if label_overrides:
        for kpi in kpis:
            kpi["label"] = label_overrides.get(kpi["label"], kpi["label"])

    # --- Assemble Universal Contract ---
    return {
        "meta": {
            "reportId": report_id,
            "reportType": report_type,
            "title": _report_title(report_type),
            "customerName": contract["customerName"],
            "contractId": contract["contractId"],
            "contractTier": contract["contractTier"],
            "serviceName": contract["serviceName"],
            "generatedAt": datetime.now(timezone.utc).isoformat(),
        },
        "kpis": kpis,
        "presentation": trend["presentation"],
        "schema": trend["schema"],
        "data": trend["data"],
        "atRiskAssets": at_risk_assets,
    }


def _report_title(report_type: str) -> str:
    return {
        "service_performance": "Service Performance Summary",
        "compliance":          "Compliance Report",
        "assets":              "Asset Health Report",
    }.get(report_type, "Service Report")
