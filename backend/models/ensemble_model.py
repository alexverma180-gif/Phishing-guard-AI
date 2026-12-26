"""
Multi-Modal Ensemble Model
"""
import numpy as np
from typing import Dict
import json
import os
from datetime import datetime
from loguru import logger
from models.url_detector import URLDetector
from models.email_detector import EmailDetector
from models.visual_detector import VisualDetector

class EnsembleDetector:
    def __init__(self):
        self.url_detector = URLDetector()
        self.email_detector = EmailDetector()
        self.visual_detector = VisualDetector()
        self.weights = {'url': 0.35, 'email': 0.30, 'visual': 0.20, 'behavioral': 0.15}
        self.performance_history = {'url': [], 'email': [], 'visual': [], 'behavioral': []}
        self.detection_log = []
        self.weights_path = "models/ensemble_weights.json"

    def load_models(self):
        logger.info("Loading ensemble sub-models...")

    def detect_multimodal(self, url: str = None, email: Dict = None, screenshot_path: str = None, behavioral_data: Dict = None) -> Dict:
        results = {}
        detection_id = f"det_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{np.random.randint(10000)}"
        if url:
            try: results['url'] = self.url_detector.predict(url)
            except Exception as e: results['url'] = {'error': str(e), 'is_phishing': False, 'confidence': 0.5}
        if email:
            try: results['email'] = self.email_detector.predict(email)
            except Exception as e: results['email'] = {'error': str(e), 'is_phishing': False, 'confidence': 0.5}
        if screenshot_path:
            try: results['visual'] = self.visual_detector.predict(screenshot_path)
            except Exception as e: results['visual'] = {'error': str(e), 'is_phishing': False, 'confidence': 0.5}
        if behavioral_data:
            results['behavioral'] = self._behavioral_detect(behavioral_data)
        ensemble_result = self._fuse_results(results)
        ensemble_result['detection_id'] = detection_id
        ensemble_result['timestamp'] = datetime.now().isoformat()
        ensemble_result['individual_results'] = results
        ensemble_result['weights_used'] = self.weights.copy()
        self.detection_log.append(ensemble_result)
        return ensemble_result

    def _fuse_results(self, results: Dict) -> Dict:
        phishing_scores = []
        weights_used = []
        for modality, weight in self.weights.items():
            if modality in results and 'is_phishing' in results[modality]:
                score = results[modality].get('phishing_probability', 0.5)
                confidence = results[modality].get('confidence', 0.5)
                adjusted_weight = weight * confidence
                phishing_scores.append(score * adjusted_weight)
                weights_used.append(adjusted_weight)
        if not weights_used:
            return {'is_phishing': False, 'confidence': 0.5, 'phishing_probability': 0.5, 'method': 'no_data'}
        total_weight = sum(weights_used)
        weighted_score = sum(phishing_scores) / total_weight if total_weight > 0 else 0.5
        threshold = 0.5
        is_phishing = weighted_score > threshold
        return {'is_phishing': bool(is_phishing), 'confidence': float(max(weighted_score, 1 - weighted_score)), 'phishing_probability': float(weighted_score), 'legitimate_probability': float(1 - weighted_score), 'threshold_used': float(threshold), 'method': 'weighted_ensemble_fusion', 'modalities_used': list(results.keys())}

    def _behavioral_detect(self, data: Dict) -> Dict:
        risk_score = 0.0
        if data.get('time_on_page', 30) < 5: risk_score += 0.2
        if data.get('typing_speed', 30) > 100 or data.get('typing_speed', 30) < 5: risk_score += 0.15
        if data.get('previous_visits', 0) == 0: risk_score += 0.1
        if 'redirect' in data.get('referrer', '').lower(): risk_score += 0.2
        risk_score = min(1.0, risk_score)
        return {'is_phishing': risk_score > 0.5, 'confidence': risk_score, 'phishing_probability': risk_score, 'features': data, 'model': 'Behavioral Heuristic Detector'}

    def update_weights(self, feedback: Dict):
        pass # Simplified for demo

    def get_stats(self) -> Dict:
        total_detections = len(self.detection_log)
        phishing_detected = sum(1 for d in self.detection_log if d.get('is_phishing'))
        return {'total_detections': total_detections, 'phishing_detected': phishing_detected, 'legitimate_detected': total_detections - phishing_detected, 'phishing_rate': phishing_detected / max(total_detections, 1), 'current_weights': self.weights, 'performance_history': {modality: {'samples': len(history)} for modality, history in self.performance_history.items()}}
