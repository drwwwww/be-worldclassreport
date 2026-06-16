"""
A2UI Message Builder.

Converts merged report data into A2UI v0.9 protocol messages.
The orchestrator calls build_a2ui_messages() and this module decides,
using business rules, which components to include and how to arrange them.

Layout is driven by report_type stored in report_data["meta"]["reportType"]:
  - service_performance: KPI grid + trend chart + risk table
  - compliance:          ComplianceSummaryBanner + trend chart (no assets)
  - assets:              AssetDetailGrid with one card per asset (no KPIs/chart)

TODO: Replace the rule-based logic below with an LLM call when ready.
      The output shape (list of A2UI messages) stays exactly the same.
"""


def build_a2ui_messages(report_data: dict, chart_type_overrides: dict[str, str] | None = None) -> list:
    """Build A2UI protocol messages from the assembled report data."""
    report_type = report_data.get("meta", {}).get("reportType", "service_performance")
    overrides = chart_type_overrides or {}

    if report_type == "compliance":
        components, data_model = _compliance_layout(report_data, overrides)
    elif report_type == "assets":
        components, data_model = _assets_layout(report_data)
    else:
        components, data_model = _service_performance_layout(report_data, overrides)

    return [
        {
            "version": "v0.9",
            "createSurface": {
                "surfaceId": "service-report",
                "catalogId": "urn:service-report-catalog:v1",
            },
        },
        {
            "version": "v0.9",
            "updateComponents": {
                "surfaceId": "service-report",
                "root": "root",
                "components": components,
            },
        },
        {
            "version": "v0.9",
            "updateDataModel": {
                "surfaceId": "service-report",
                "value": data_model,
            },
        },
    ]


# ---------------------------------------------------------------------------
# Layout builders — one per report type
# Each returns (components_list, data_model_dict)
# ---------------------------------------------------------------------------

def _service_performance_layout(report_data: dict, chart_type_overrides: dict[str, str] | None = None):
    """
    service_performance: KPI grid → trend chart → risk table (if assets present).
    chart_type_overrides: { "trend-chart": "bar" | "line" } — FSM override.
    """
    kpis = report_data.get("kpis", [])
    at_risk_assets = report_data.get("atRiskAssets", [])

    root_children = ["kpi-grid", "trend-chart"]
    if at_risk_assets:
        root_children.append("risk-table")

    components = [
        {"id": "root", "component": "Column", "children": {"explicitList": root_children}},
        {
            "id": "kpi-grid",
            "component": "KpiGrid",
            "children": {"template": {"dataBinding": "/kpis", "componentId": "kpi-card-template"}},
        },
        {"id": "kpi-card-template", "component": "KpiCard", "props": {"kpi": {"path": "/"}}},
        {
            "id": "trend-chart",
            "component": "ServiceTrendChart",
            "props": {
                "data": {"path": "/data"},
                "presentation": {"path": "/presentation"},
                "schema": {"path": "/schema"},
            },
        },
    ]

    if at_risk_assets:
        components.append(
            {"id": "risk-table", "component": "RiskTable", "props": {"assets": {"path": "/atRiskAssets"}}}
        )

    presentation = dict(report_data.get("presentation", {}))
    if chart_type_overrides and "trend-chart" in chart_type_overrides:
        presentation = {**presentation, "recommendedChart": chart_type_overrides["trend-chart"]}

    data_model = {
        "kpis": kpis,
        "data": report_data.get("data", []),
        "presentation": presentation,
        "schema": report_data.get("schema", {}),
        "atRiskAssets": at_risk_assets,
        "meta": report_data.get("meta", {}),
    }
    return components, data_model


def _compliance_layout(report_data: dict, chart_type_overrides: dict[str, str] | None = None):
    """
    compliance: ComplianceSummaryBanner (3 KPI scores) → trend chart.
    No asset section — this report is purely about SLA compliance metrics.
    """
    kpis = report_data.get("kpis", [])

    components = [
        {"id": "root", "component": "Column", "children": {"explicitList": ["compliance-banner", "trend-chart"]}},
        {
            "id": "compliance-banner",
            "component": "ComplianceSummaryBanner",
            "props": {"kpis": {"path": "/kpis"}},
        },
        {
            "id": "trend-chart",
            "component": "ServiceTrendChart",
            "props": {
                "data": {"path": "/data"},
                "presentation": {"path": "/presentation"},
                "schema": {"path": "/schema"},
            },
        },
    ]

    presentation = dict(report_data.get("presentation", {}))
    if chart_type_overrides and "trend-chart" in chart_type_overrides:
        presentation = {**presentation, "recommendedChart": chart_type_overrides["trend-chart"]}

    data_model = {
        "kpis": kpis,
        "data": report_data.get("data", []),
        "presentation": presentation,
        "schema": report_data.get("schema", {}),
        "meta": report_data.get("meta", {}),
    }
    return components, data_model


def _assets_layout(report_data: dict):
    """
    assets: AssetDetailGrid → one AssetDetailCard per asset.
    No KPI section, no trend chart — asset health is the entire report.
    """
    at_risk_assets = report_data.get("atRiskAssets", [])

    components = [
        {"id": "root", "component": "Column", "children": {"explicitList": ["asset-grid"]}},
        {
            "id": "asset-grid",
            "component": "AssetDetailGrid",
            "children": {
                "template": {
                    "dataBinding": "/atRiskAssets",
                    "componentId": "asset-card-template",
                }
            },
        },
        {
            "id": "asset-card-template",
            "component": "AssetDetailCard",
            "props": {"asset": {"path": "/"}},
        },
    ]

    data_model = {
        "atRiskAssets": at_risk_assets,
        "meta": report_data.get("meta", {}),
    }
    return components, data_model

    """
    Build A2UI protocol messages from the assembled report data.

    Business rules embedded here decide the surface layout:
    - Always include KPI grid and trend chart
    - Only include risk table if there are at-risk assets to show
    - Future: tier-based, region-based, or LLM-driven layout decisions
    """
    kpis = report_data.get("kpis", [])
    at_risk_assets = report_data.get("atRiskAssets", [])

    # --- Business Rules: decide which sections appear ---
    root_children = ["kpi-grid", "trend-chart"]

    # Rule: only render the risk table if there are assets to display
    if at_risk_assets:
        root_children.append("risk-table")

    # Rule: Gold tier always gets risk table (even if empty, show the section)
    # Uncomment when tier logic is needed:
    # if report_data.get("meta", {}).get("contractTier") == "Gold":
    #     if "risk-table" not in root_children:
    #         root_children.append("risk-table")

    # --- Build Component Definitions ---
    components = [
        # Root: vertical column layout
        {
            "id": "root",
            "component": "Column",
            "children": {"explicitList": root_children},
        },
        # KPI Grid: renders one KpiCard per item in /kpis via template
        {
            "id": "kpi-grid",
            "component": "KpiGrid",
            "children": {
                "template": {
                    "dataBinding": "/kpis",
                    "componentId": "kpi-card-template",
                }
            },
        },
        # KPI Card template: used once per KPI item in the array
        # path "/" resolves to the current array item (the whole KpiMetric object)
        {
            "id": "kpi-card-template",
            "component": "KpiCard",
            "props": {
                "kpi": {"path": "/"},
            },
        },
        # Trend Chart: binds to data, presentation config, and schema from data model
        {
            "id": "trend-chart",
            "component": "ServiceTrendChart",
            "props": {
                "data": {"path": "/data"},
                "presentation": {"path": "/presentation"},
                "schema": {"path": "/schema"},
            },
        },
    ]

    # Conditionally add the risk table component definition
    if at_risk_assets:
        components.append(
            {
                "id": "risk-table",
                "component": "RiskTable",
                "props": {
                    "assets": {"path": "/atRiskAssets"},
                },
            }
        )

    # --- Assemble the three A2UI messages ---
    return [
        # 1. Create the surface and declare which catalog it uses
        {
            "version": "v0.9",
            "createSurface": {
                "surfaceId": "service-report",
                "catalogId": "urn:service-report-catalog:v1",
            },
        },
        # 2. Define the component tree (structure)
        {
            "version": "v0.9",
            "updateComponents": {
                "surfaceId": "service-report",
                "root": "root",
                "components": components,
            },
        },
        # 3. Populate the data model (state that components bind to)
        {
            "version": "v0.9",
            "updateDataModel": {
                "surfaceId": "service-report",
                "value": {
                    "kpis": kpis,
                    "data": report_data.get("data", []),
                    "presentation": report_data.get("presentation", {}),
                    "schema": report_data.get("schema", {}),
                    "atRiskAssets": at_risk_assets,
                    "meta": report_data.get("meta", {}),
                },
            },
        },
    ]
