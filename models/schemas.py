from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class BiasReport(BaseModel):
    filename: str
    target_column: str
    sensitive_column: str
    bias_score: float
    bias_level: str
    affected_groups: dict
    gemini_explanation: str
    debiasing_suggestions: List[str]

class ReportResponse(BaseModel):
    id: str
    filename: str
    bias_score: float
    bias_level: str
    gemini_explanation: str
    created_at: datetime