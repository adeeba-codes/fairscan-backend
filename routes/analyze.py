from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
import pandas as pd
import io
from services.bias_engine import analyze_bias, debias_dataset
from services.gemini_service import generate_explanation
from services.superbase_services import save_report

router = APIRouter()

@router.post("/analyze")
async def analyze_csv(
    file: UploadFile = File(...),
    target_col: str = Form(...),
    sensitive_col: str = Form(...)
):
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(400, "Only CSV files are supported")
    
    # Read CSV
    try:
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
    except Exception:
        raise HTTPException(400, "Could not read CSV file")
    
    # Validate columns exist
    if target_col not in df.columns:
        raise HTTPException(400, f"Column '{target_col}' not found in CSV")
    if sensitive_col not in df.columns:
        raise HTTPException(400, f"Column '{sensitive_col}' not found in CSV")
    
    # Run bias analysiss
    bias_result = analyze_bias(df, target_col, sensitive_col)
    
    # Get Gemini explanation
    gemini_result = generate_explanation(
        bias_score=bias_result["bias_score"],
        bias_level=bias_result["bias_level"],
        sensitive_col=sensitive_col,
        target_col=target_col,
        affected_groups=bias_result["affected_groups"]
    )
    
    # Save to Supabase
    report = save_report({
        "filename": file.filename,
        "target_column": target_col,
        "sensitive_column": sensitive_col,
        "bias_score": bias_result["bias_score"],
        "bias_level": bias_result["bias_level"],
        "affected_groups": bias_result["affected_groups"],
        "gemini_explanation": gemini_result["explanation"],
        "debiasing_suggestions": gemini_result["suggestions"]
    })
    
    return {
        "success": True,
        "report_id": report["id"] if report else None,
        "filename": file.filename,
        "bias_score": bias_result["bias_score"],
        "bias_level": bias_result["bias_level"],
        "affected_groups": bias_result["affected_groups"],
        "total_rows": bias_result["total_rows"],
        "explanation": gemini_result["explanation"],
        "impact": gemini_result["impact"],
        "suggestions": gemini_result["suggestions"]
    }

@router.get("/columns")
async def get_columns(file: UploadFile = File(...)):
    """Return CSV column names for dropdowns"""
    contents = await file.read()
    df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
    return {"columns": df.columns.tolist()}

@router.post("/download-clean")
async def download_clean_csv(
    file: UploadFile = File(...),
    sensitive_col: str = Form(...)
):
    """Return debiased CSV for download"""
    contents = await file.read()
    df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
    clean_df = debias_dataset(df, sensitive_col)
    
    stream = io.StringIO()
    clean_df.to_csv(stream, index=False)
    stream.seek(0)
    
    return StreamingResponse(
        io.BytesIO(stream.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=clean_{file.filename}"}
    )