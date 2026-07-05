from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class AnalysisResult(BaseModel):
    summary: str
    suggestions: List[str]
    issues: List[str]
    security_concerns: List[str]
    timestamp: datetime

class CodeAnalysisRequest(BaseModel):
    filename: str
    content: str

class AnalysisResponse(BaseModel):
    success: bool
    result: Optional[AnalysisResult] = None
    error: Optional[str] = None 