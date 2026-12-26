"""
API Routes for PhishGuard AI
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, List

router = APIRouter()

class URLDetectionRequest(BaseModel):
    url: str
    include_explanation: bool = True

class EmailDetectionRequest(BaseModel):
    subject: str
    body: str
    sender: str
    headers: Optional[Dict] = {}
    has_attachment: bool = False
    attachment_types: Optional[List[str]] = []
    include_explanation: bool = True

class VisualDetectionRequest(BaseModel):
    screenshot_url: Optional[str] = None
    include_explanation: bool = True

class MultiModalRequest(BaseModel):
    url: Optional[str] = None
    email: Optional[EmailDetectionRequest] = None
    screenshot_url: Optional[str] = None
    behavioral_data: Optional[Dict] = None
    include_explanation: bool = True

class FeedbackRequest(BaseModel):
    detection_id: str
    actual_label: bool
    comments: Optional[str] = None

detection_results = {}

@router.post("/detect/url")
async def detect_url(request: URLDetectionRequest):
    from app import ensemble_model
    if ensemble_model is None: raise HTTPException(status_code=503, detail="Models not loaded")
    try:
        result = ensemble_model.detect_multimodal(url=request.url)
        detection_results[result['detection_id']] = result
        response = {"detection_id": result['detection_id'], "url": request.url, "is_phishing": result['is_phishing'], "confidence": result['confidence'], "phishing_probability": result['phishing_probability'], "timestamp": result['timestamp'], "model": "Multi-Modal Ensemble (URL-focused)"}
        if request.include_explanation:
            reasons = []
            features = result.get('individual_results', {}).get('url', {}).get('features', {})
            if features.get('has_at_symbol'): reasons.append("URL contains '@' symbol")
            if features.get('uses_https') == 0: reasons.append("URL does not use HTTPS")
            if features.get('domain_has_ip'): reasons.append("URL uses IP address")
            if features.get('has_suspicious_tld'): reasons.append("Suspicious TLD")
            if features.get('has_random_string'): reasons.append("Random-looking domain")
            if features.get('is_shortened'): reasons.append("Shortened URL")
            if features.get('has_homoglyphs'): reasons.append("Homoglyph characters detected")
            if not reasons: reasons.append("URL appears legitimate based on analyzed features")
            response['explanation'] = {"verdict": "PHISHING" if result['is_phishing'] else "LEGITIMATE", "confidence": f"{result['confidence']*100:.1f}%", "reasons": reasons, "risk_level": "HIGH" if result['phishing_probability'] > 0.7 else "MEDIUM" if result['phishing_probability'] > 0.4 else "LOW"}
        return response
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@router.post("/detect/email")
async def detect_email(request: EmailDetectionRequest):
    from app import ensemble_model
    if ensemble_model is None: raise HTTPException(status_code=503, detail="Models not loaded")
    try:
        email_dict = request.dict()
        result = ensemble_model.detect_multimodal(email=email_dict)
        detection_results[result['detection_id']] = result
        response = {"detection_id": result['detection_id'], "is_phishing": result['is_phishing'], "confidence": result['confidence'], "phishing_probability": result['phishing_probability'], "timestamp": result['timestamp'], "model": "Multi-Modal Ensemble (Email-focused)"}
        if request.include_explanation:
            reasons = []
            features = result.get('individual_results', {}).get('email', {}).get('features', {})
            if features.get('urgency_score', 0) > 2: reasons.append("Urgent language detected")
            if features.get('threat_score', 0) > 2: reasons.append("Threatening language about account security")
            if features.get('num_urls', 0) > 3: reasons.append("Unusually high number of links")
            if features.get('has_shortened_urls'): reasons.append("Shortened URLs found")
            if features.get('sender_domain_mismatch'): reasons.append("Sender domain mismatch")
            if features.get('has_attachment'): reasons.append("Contains attachments")
            if features.get('has_typos', 0) > 2: reasons.append("Multiple spelling errors")
            if features.get('brand_mentions', 0) > 0 and features.get('is_free_email'): reasons.append("Brand impersonation via free email")
            if features.get('has_html') and features.get('has_forms'): reasons.append("HTML forms detected (credential harvesting risk)")
            if not reasons: reasons.append("Email appears legitimate based on analyzed features")
            response['explanation'] = {"verdict": "PHISHING" if result['is_phishing'] else "LEGITIMATE", "confidence": f"{result['confidence']*100:.1f}%", "reasons": reasons, "risk_level": "HIGH" if result['phishing_probability'] > 0.7 else "MEDIUM" if result['phishing_probability'] > 0.4 else "LOW"}
        return response
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@router.post("/detect/visual")
async def detect_visual(request: VisualDetectionRequest):
    from app import ensemble_model
    if ensemble_model is None: raise HTTPException(status_code=503, detail="Models not loaded")
    try:
        result = ensemble_model.detect_multimodal(screenshot_path=request.screenshot_url)
        detection_results[result['detection_id']] = result
        return {"detection_id": result['detection_id'], "is_phishing": result['is_phishing'], "confidence": result['confidence'], "phishing_probability": result['phishing_probability'], "timestamp": result['timestamp'], "model": "Multi-Modal Ensemble (Visual-focused)"}
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@router.post("/detect/multimodal")
async def detect_multimodal(request: MultiModalRequest):
    from app import ensemble_model
    if ensemble_model is None: raise HTTPException(status_code=503, detail="Models not loaded")
    try:
        email_dict = request.email.dict() if request.email else None
        result = ensemble_model.detect_multimodal(url=request.url, email=email_dict, screenshot_path=request.screenshot_url, behavioral_data=request.behavioral_data)
        detection_results[result['detection_id']] = result
        response = {"detection_id": result['detection_id'], "is_phishing": result['is_phishing'], "confidence": result['confidence'], "phishing_probability": result['phishing_probability'], "legitimate_probability": result['legitimate_probability'], "threshold_used": result['threshold_used'], "weights_used": result['weights_used'], "modalities_used": result['modalities_used'], "timestamp": result['timestamp'], "model": "PhishGuard AI Multi-Modal Ensemble"}
        if request.include_explanation:
            prob = result['phishing_probability']
            recommendation = "🚨 HIGH RISK: Do not click any links." if prob > 0.8 else "⚠️ MEDIUM-HIGH RISK: Proceed with extreme caution." if prob > 0.6 else "⚡ MEDIUM RISK: Exercise caution." if prob > 0.4 else "✅ LOW-MEDIUM RISK: Likely legitimate but verify." if prob > 0.2 else "✅ LOW RISK: Appears to be legitimate."
            response['explanation'] = {"overall_verdict": "PHISHING" if result['is_phishing'] else "LEGITIMATE", "overall_confidence": f"{result['confidence']*100:.1f}%", "phishing_probability": f"{result['phishing_probability']*100:.1f}%", "risk_level": "HIGH" if prob > 0.7 else "MEDIUM" if prob > 0.4 else "LOW", "modalities_analyzed": result.get('modalities_used', []), "weights_used": result.get('weights_used', {}), "recommendation": recommendation}
            response['individual_results'] = result.get('individual_results', {})
        return response
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@router.get("/explain/{detection_id}")
async def get_explanation(detection_id: str):
    if detection_id not in detection_results: raise HTTPException(status_code=404, detail="Detection not found")
    result = detection_results[detection_id]
    return {"detection_id": detection_id, "individual_results": result.get('individual_results', {})}

@router.get("/stats")
async def get_stats():
    from app import ensemble_model
    if ensemble_model is None: raise HTTPException(status_code=503, detail="Models not loaded")
    return ensemble_model.get_stats()

@router.post("/feedback")
async def submit_feedback(request: FeedbackRequest):
    from app import ensemble_model, adaptive_learner
    if ensemble_model is None or adaptive_learner is None: raise HTTPException(status_code=503, detail="Systems not ready")
    detection = detection_results.get(request.detection_id)
    if detection:
        feedback_data = {'detection_id': request.detection_id, 'actual_label': request.actual_label, 'features': detection.get('individual_results', {})}
        ensemble_model.update_weights(feedback_data)
    adaptive_result = adaptive_learner.process_feedback({'actual_label': request.actual_label, 'predicted_label': detection.get('is_phishing', False) if detection else None, 'confidence': detection.get('confidence', 0.5) if detection else 0.5, 'features': detection.get('individual_results', {}) if detection else {}, 'modality': 'multimodal'})
    return {"status": "success", "feedback_processed": True, "adaptive_learning_result": adaptive_result}

@router.get("/drift-report")
async def get_drift_report():
    from app import adaptive_learner
    if adaptive_learner is None: raise HTTPException(status_code=503, detail="Adaptive learner not ready")
    return adaptive_learner.get_drift_report()
