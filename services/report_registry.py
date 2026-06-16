"""
In-memory report registry.
Maps UUID report IDs to report configuration (customer, contract, type).
TODO: Replace with a real database (PostgreSQL, DynamoDB, etc.) for production.
"""

import uuid
from datetime import datetime, timezone


# In-memory store: { reportId: { ...config } }
_registry: dict[str, dict] = {}


def create_report(customer_name: str, contract_id: str, customer_email: str, report_type: str) -> str:
    """Create and register a new report. Returns the new report UUID."""
    report_id = str(uuid.uuid4())
    _registry[report_id] = {
        "reportId": report_id,
        "customerName": customer_name,
        "contractId": contract_id,
        "customerEmail": customer_email,
        "reportType": report_type,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    return report_id


def get_report_config(report_id: str) -> dict | None:
    """Look up a report config by ID. Returns None if not found."""
    return _registry.get(report_id)


def update_report_customization(
    report_id: str,
    visible_kpis: list[str] | None,
    label_overrides: dict[str, str],
    visible_tabs: list[str] | None = None,
    visible_components: list[str] | None = None,
    chart_type_overrides: dict[str, str] | None = None,
    field_label_overrides: dict[str, str] | None = None,
    visible_series: dict[str, list[str] | None] | None = None,
    visible_assets: list[str] | None = None,
    kpi_order: list[str] | None = None,
    tab_order: list[str] | None = None,
    section_order: list[str] | None = None,
) -> dict | None:
    entry = _registry.get(report_id)
    if not entry:
        return None
    entry["visibleKpis"] = visible_kpis
    entry["labelOverrides"] = label_overrides
    entry["visibleTabs"] = visible_tabs
    entry["visibleComponents"] = visible_components
    entry["chartTypeOverrides"] = chart_type_overrides or {}
    entry["fieldLabelOverrides"] = field_label_overrides or {}
    entry["visibleSeries"] = visible_series or {}
    entry["visibleAssets"] = visible_assets
    entry["kpiOrder"] = kpi_order
    entry["tabOrder"] = tab_order
    entry["sectionOrder"] = section_order
    return entry


def list_reports() -> list[dict]:
    """Return all registered reports (for admin/debugging)."""
    return list(_registry.values())
