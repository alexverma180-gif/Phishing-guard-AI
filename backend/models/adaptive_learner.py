"""
Adaptive Online Learning Module
"""
import numpy as np
from typing import Dict
from datetime import datetime
from collections import deque
import json
import os
from loguru import logger

class AdaptiveLearner:
    def __init__(self, buffer_size: int = 1000, drift_threshold: float = 0.1):
        self.buffer_size = buffer_size
        self.drift_threshold = drift_threshold
        self.recent_samples = deque(maxlen=buffer_size)
        self.recent_accuracy = deque(maxlen=100)
        self.baseline_accuracy = 0.95
        self.samples_since_last_update = 0
        self.update_interval = 100
        self.stats = {'total_feedback': 0, 'model_updates': 0, 'drifts_detected': 0, 'last_update': None}

    def initialize(self):
        logger.info("Adaptive Learner initialized")

    def process_feedback(self, feedback: Dict) -> Dict:
        self.stats['total_feedback'] += 1
        sample = {'features': feedback.get('features', {}), 'label': feedback.get('actual_label'), 'prediction': feedback.get('predicted_label'), 'confidence': feedback.get('confidence', 0.5), 'timestamp': datetime.now().isoformat(), 'modality': feedback.get('modality', 'unknown')}
        self.recent_samples.append(sample)
        is_correct = sample['label'] == sample['prediction']
        self.recent_accuracy.append(1.0 if is_correct else 0.0)
        self.samples_since_last_update += 1
        update_performed = False
        if self.samples_since_last_update >= self.update_interval:
            update_performed = True
            self.stats['model_updates'] += 1
            self.stats['last_update'] = datetime.now().isoformat()
            self.samples_since_last_update = 0
        drift_detected = False
        if len(self.recent_accuracy) >= 50:
            recent_acc = np.mean(list(self.recent_accuracy)[-50:])
            older_acc = np.mean(list(self.recent_accuracy)[-100:-50]) if len(self.recent_accuracy) >= 100 else self.baseline_accuracy
            if older_acc - recent_acc > self.drift_threshold:
                drift_detected = True
                self.stats['drifts_detected'] += 1
        return {'feedback_processed': True, 'drift_detected': drift_detected, 'update_performed': update_performed, 'current_accuracy': float(np.mean(self.recent_accuracy)) if self.recent_accuracy else None, 'samples_in_buffer': len(self.recent_samples)}

    def get_drift_report(self) -> Dict:
        return {'baseline_accuracy': self.baseline_accuracy, 'recent_accuracy': float(np.mean(self.recent_accuracy)) if self.recent_accuracy else None, 'drift_detected': False, 'samples_since_last_update': self.samples_since_last_update, 'total_updates': self.stats['model_updates'], 'total_drifts': self.stats['drifts_detected']}
