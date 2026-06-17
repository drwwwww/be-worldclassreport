from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models.report import CreateReportRequest, CreateReportResponse
from services.report_registry import create_report, get_report_config, list_reports, update_report_customization
from services.orchestrator import build_report
from services.a2ui_builder import build_a2ui_messages

app = FastAPI(title="UI Report GenAI — Orchestrator API", version="0.1.0")

import os

# Allow localhost for dev + any Vercel deployment URL via env var
_frontend_url = os.environ.get("FRONTEND_URL", "")
_allowed_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
if _frontend_url:
    _allowed_origins.append(_frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "report-orchestrator"}


@app.post("/api/reports/create", response_model=CreateReportResponse)
def create_report_endpoint(body: CreateReportRequest):
    """
    Customer service rep submits a request to generate a report for a customer.
    Returns a unique reportId and a shareable URL to send to the customer.
    """
    report_id = create_report(
        customer_name=body.customerName,
        contract_id=body.contractId,
        customer_email=body.customerEmail,
        report_type=body.reportType,
    )
    return CreateReportResponse(
        reportId=report_id,
        reportUrl=f"{_frontend_url or 'http://localhost:3000'}/report/{report_id}",
        customerName=body.customerName,
        contractId=body.contractId,
    )


@app.get("/api/reports/{report_id}")
def get_report(report_id: str):
    """
    Fetch the full Universal Contract for a given report ID.
    Called by the frontend when the customer opens their report link.
    """
    config = get_report_config(report_id)
    if not config:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")

    contract = build_report(
        report_id=report_id,
        customer_name=config["customerName"],
        contract_id=config["contractId"],
        report_type=config.get("reportType", "service_performance"),
        visible_kpis=config.get("visibleKpis"),
        label_overrides=config.get("labelOverrides", {}),
    )
    return contract


@app.get("/api/reports/{report_id}/a2ui")
def get_report_a2ui(report_id: str, raw: bool = False):
    """
    Fetch A2UI messages for a given report ID.
    raw=True (used by edit mode) skips KPI/label filtering so the FSM sees
    the full unfiltered data and can toggle any KPI back on.
    """
    config = get_report_config(report_id)
    if not config:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")

    contract = build_report(
        report_id=report_id,
        customer_name=config["customerName"],
        contract_id=config["contractId"],
        report_type=config.get("reportType", "service_performance"),
        # raw=True skips server-side filtering so the editor sees all KPIs/assets
        visible_kpis=None if raw else config.get("visibleKpis"),
        label_overrides={} if raw else config.get("labelOverrides", {}),
    )
    messages = build_a2ui_messages(contract, chart_type_overrides=config.get("chartTypeOverrides"))

    # Always return customization so the frontend can initialise state correctly.
    # Fields that haven't been set will be null/empty — the frontend handles those as defaults.
    customization = {
        "visibleKpis": config.get("visibleKpis"),
        "labelOverrides": config.get("labelOverrides", {}),
        "visibleTabs": config.get("visibleTabs"),
        "visibleComponents": config.get("visibleComponents"),
        "chartTypeOverrides": config.get("chartTypeOverrides", {}),
        "fieldLabelOverrides": config.get("fieldLabelOverrides", {}),
        "visibleSeries": config.get("visibleSeries", {}),
        "visibleAssets": config.get("visibleAssets"),
        "kpiOrder": config.get("kpiOrder"),
        "tabOrder": config.get("tabOrder"),
        "sectionOrder": config.get("sectionOrder"),
    }

    return {
        "messages": messages,
        "contract": contract,
        "customization": customization,
    }


@app.patch("/api/reports/{report_id}/customize")
def customize_report(report_id: str, body: dict):
    """
    FSM endpoint: persist KPI visibility and label overrides for a report.
    Body: { visibleKpis: list[str] | null, labelOverrides: { [original]: display } }
    These are applied server-side so the customer's link always reflects the saved state.
    """
    config = get_report_config(report_id)
    if not config:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")

    updated = update_report_customization(
        report_id=report_id,
        visible_kpis=body.get("visibleKpis"),
        label_overrides=body.get("labelOverrides", {}),
        visible_tabs=body.get("visibleTabs"),
        visible_components=body.get("visibleComponents"),
        chart_type_overrides=body.get("chartTypeOverrides", {}),
        field_label_overrides=body.get("fieldLabelOverrides", {}),
        visible_series=body.get("visibleSeries", {}),
        visible_assets=body.get("visibleAssets"),
        kpi_order=body.get("kpiOrder"),
        tab_order=body.get("tabOrder"),
        section_order=body.get("sectionOrder"),
    )
    return {"ok": True, "config": updated}


@app.get("/api/reports")
def list_reports_endpoint():
    """Admin endpoint: list all created reports (debug use)."""
    return list_reports()
