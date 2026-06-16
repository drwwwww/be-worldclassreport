"""
Mock Salesforce data source.
Simulates data that would come from a Salesforce service contract / KPI API.
Replace fetch_contract_data() and fetch_kpi_metrics() with real SF SDK calls.
"""

from datetime import datetime


def fetch_contract_data(contract_id: str, customer_name: str) -> dict:
    """Simulates a Salesforce Service Contract lookup."""
    # TODO: Replace with real Salesforce SDK call
    # e.g. sf.query(f"SELECT ... FROM ServiceContract WHERE Id = '{contract_id}'")
    return {
        "contractId": contract_id,
        "customerName": customer_name,
        "contractTier": "Gold",
        "serviceName": "Prema Premier Service",
        "startDate": "2025-04-01",
        "endDate": "2026-03-31",
    }


def fetch_kpi_metrics() -> list[dict]:
    """Simulates Salesforce KPI metric records for the rolling 13-month window."""
    # TODO: Replace with real Salesforce API / Einstein Analytics call
    return [
        {
            "label": "PM Compliance",
            "value": "94%",
            "mom": "+1.2%",
            "momDirection": "up",
            "yoy": "+3.8%",
            "yoyDirection": "up",
            "target": "+2%",
            "targetStatus": "above",
            "insights": 2,
            "unit": "percent",
        },
        {
            "label": "Reactive Compliance",
            "value": "89%",
            "mom": "-2.1%",
            "momDirection": "down",
            "yoy": "-1.0%",
            "yoyDirection": "down",
            "target": "-3%",
            "targetStatus": "on_track",
            "insights": 1,
            "unit": "percent",
        },
        {
            "label": "Remote Compliance",
            "value": "89%",
            "mom": "0.4 hrs",
            "momDirection": "flat",
            "yoy": "+6%",
            "yoyDirection": "up",
            "target": "90%",
            "targetStatus": "below",
            "insights": 0,
            "unit": "hours",
        },
        {
            "label": "CSAT",
            "value": "4.6",
            "mom": "+0.2",
            "momDirection": "up",
            "yoy": "—",
            "yoyDirection": "flat",
            "target": "On track",
            "targetStatus": "on_track",
            "insights": 0,
            "unit": "score",
        },
    ]


def fetch_trend_series() -> dict:
    """Simulates 13-month rolling compliance trend data from Salesforce reports."""
    # TODO: Replace with real Salesforce Report API call
    return {
        "presentation": {
            "recommendedChart": "line",
            "supportedCharts": ["line", "bar", "table"],
            "xAxisKey": "period",
            "yAxisKeys": ["pmCompliance", "reactiveCompliance", "remoteCompliance"],
        },
        "schema": {
            "period": {"type": "date", "label": "Month"},
            "pmCompliance": {"type": "percent", "label": "PM Compliance %"},
            "reactiveCompliance": {"type": "percent", "label": "Reactive Compliance %"},
            "remoteCompliance": {"type": "percent", "label": "Remote Compliance %"},
        },
        "data": [
            {"period": "Apr '25", "pmCompliance": 88, "reactiveCompliance": 82, "remoteCompliance": 84},
            {"period": "May '25", "pmCompliance": 90, "reactiveCompliance": 85, "remoteCompliance": 86},
            {"period": "Jun '25", "pmCompliance": 91, "reactiveCompliance": 84, "remoteCompliance": 85},
            {"period": "Jul '25", "pmCompliance": 94, "reactiveCompliance": 86, "remoteCompliance": 87},
            {"period": "Aug '25", "pmCompliance": 94, "reactiveCompliance": 87, "remoteCompliance": 88},
            {"period": "Sep '25", "pmCompliance": 92, "reactiveCompliance": 88, "remoteCompliance": 86},
            {"period": "Oct '25", "pmCompliance": 91, "reactiveCompliance": 86, "remoteCompliance": 85},
            {"period": "Nov '25", "pmCompliance": 90, "reactiveCompliance": 85, "remoteCompliance": 84},
            {"period": "Dec '25", "pmCompliance": 89, "reactiveCompliance": 84, "remoteCompliance": 83},
            {"period": "Jan '26", "pmCompliance": 91, "reactiveCompliance": 87, "remoteCompliance": 87},
            {"period": "Feb '26", "pmCompliance": 92, "reactiveCompliance": 88, "remoteCompliance": 88},
            {"period": "Mar '26", "pmCompliance": 93, "reactiveCompliance": 89, "remoteCompliance": 89},
            {"period": "Apr '26", "pmCompliance": 94, "reactiveCompliance": 89, "remoteCompliance": 90},
        ],
    }
