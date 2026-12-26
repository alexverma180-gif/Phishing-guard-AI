"""
Pydantic schemas for API validation
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from enum import Enum

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class DetectionVerdict(str, Enum):
    PHISHING = "PHISHING"
    LEGITIMATE = "LEGITIMATE"
    SUSPICIOUS = "SUSPICIOUS"

class URLAnalysisRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048, description="URL to analyze")
    include_explanation: bool = Field(True, description="Include detailed explanation")
    include_shap: bool = Field(False, description="Include SHAP values")

class EmailAnalysisRequest(BaseModel):
    subject: str = Field(..., max_length=500)
    body: str = Field(..., max_length=50000)
    sender: str = Field(..., max_length=200)
    headers: Optional[Dict[str, str]] = {}
    has_attachment: bool = False
    attachment_types: Optional[List[str]] = []
    include_explanation: bool = True

class VisualAnalysisRequest(BaseModel):
    screenshot_url: Optional[str] = None
    screenshot_base64: Optional[str] = None
    include_explanation: bool = True

class BehavioralData(BaseModel):
    time_on_page: float = Field(30, ge=0)
    mouse_movements: int = Field(50, ge=0)
    typing_speed: float = Field(30, ge=0)
    scroll_behavior: str = "normal"
    previous_visits: int = Field(0, ge=0)
    referrer: str = ""
    is_direct_navigation: bool = False

class MultiModalAnalysisRequest(BaseModel):
    url: Optional[str] = None
    email: Optional[EmailAnalysisRequest] = None
    screenshot_url: Optional[str] = None
    screenshot_base64: Optional[str] = None
    behavioral_data: Optional[BehavioralData] = None
    include_explanation: bool = True
    include_shap: bool = False

class FeedbackSubmission(BaseModel):
    detection_id: str
    actual_label: bool
    actual_risk_level: Optional[RiskLevel] = None
    comments: Optional[str] = None
    user_id: Optional[str] = None

class DetectionResponse(BaseModel):
    detection_id: str
    is_phishing: bool
    confidence: float = Field(..., ge=0, le=1)
    phishing_probability: float = Field(..., ge=0, le=1)
    legitimate_probability: float = Field(..., ge=0, le=1)
    risk_level: RiskLevel
    verdict: DetectionVerdict
    timestamp: str
    model: str
    explanation: Optional[Dict] = None
    individual_results: Optional[Dict] = None
    weights_used: Optional[Dict] = None

class StatsResponse(BaseModel):
    total_detections: int
    phishing_detected: int
    legitimate_detected: int
    phishing_rate: float
    current_weights: Dict[str, float]
    performance_history: Dict[str, Dict]
    uptime: str
