"""
Mock SAP data source.
Simulates data that would come from SAP PM (Plant Maintenance) / Asset Management.
Replace fetch_at_risk_assets() with real SAP RFC/BAPI or OData API calls.
"""


def fetch_at_risk_assets() -> list[dict]:
    """
    Simulates SAP PM equipment records with predictive risk scoring.
    TODO: Replace with real SAP OData call, e.g.:
      GET /sap/opu/odata/sap/PM_EQUIPMENT_SRV/EquipmentSet?$filter=RiskScore gt 60
    """
    return [
        {
            "id": "ASSET-001",
            "name": "Chiller #2",
            "assetType": "HVAC",
            "criticality": "Tier 1",
            "riskScore": 86,
            # signal color blocks: red=critical, orange=warning, yellow=caution, green=ok
            "signals": ["#ef4444", "#ef4444", "#f97316", "#f97316", "#eab308"],
            "recommendation": "Plan replacement study",
            "savingsEstimate": "$48K/yr energy & maintenance",
            "lastServiceDate": "2026-01-14",
            "estimatedFailureWindow": "3–6 months",
            "priority": "High",
        },
        {
            "id": "ASSET-002",
            "name": "VAV Loop A17",
            "assetType": "Controls",
            "criticality": "Tier 2",
            "riskScore": 72,
            "signals": ["#f97316", "#f97316", "#eab308", "#eab308", "#22c55e"],
            "recommendation": "Sporadic flow oscillation, hunting — recalibrate actuator",
            "savingsEstimate": "$8K/yr energy + downtime",
            "lastServiceDate": "2025-11-03",
            "estimatedFailureWindow": "6–12 months",
            "priority": "Medium",
        },
        {
            "id": "ASSET-003",
            "name": "Boiler #1",
            "assetType": "Mechanical",
            "criticality": "Tier 1",
            "riskScore": 73,
            "signals": ["#ef4444", "#f97316", "#f97316", "#eab308", "#22c55e"],
            "recommendation": "Bearing wear monitor — schedule inspection",
            "savingsEstimate": "",
            "lastServiceDate": "2025-12-20",
            "estimatedFailureWindow": "6–9 months",
            "priority": "High",
        },
        {
            "id": "ASSET-004",
            "name": "AHU-3",
            "assetType": "HVAC",
            "criticality": "Tier 2",
            "riskScore": 66,
            "signals": ["#f97316", "#eab308", "#eab308", "#22c55e", "#22c55e"],
            "recommendation": "Efficiency tuning — coil cleaning recommended",
            "savingsEstimate": "",
            "lastServiceDate": "2026-02-28",
            "estimatedFailureWindow": "9–12 months",
            "priority": "Medium",
        },
    ]
