from fastapi import APIRouter, HTTPException
from services.superbase_services import get_all_reports, get_report_by_id

router = APIRouter()

@router.get("/reports")
async def list_reports():
    reports = get_all_reports()
    return {"reports": reports}

@router.get("/reports/{report_id}")
async def get_report(report_id: str):
    report = get_report_by_id(report_id)
    if not report:
        raise HTTPException(404, "Report not found")
    return report