"""
URL-based Phishing Detector using XGBoost
"""
import re
import urllib.parse
from typing import Dict, List
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
from loguru import logger

class URLFeatureExtractor:
    def extract_features(self, url: str) -> Dict:
        features = {}
        features['url_length'] = len(url)
        features['has_at_symbol'] = 1 if '@' in url else 0
        features['has_double_slash'] = 1 if '//' in url[8:] else 0
        features['has_dash_in_domain'] = 1 if '-' in self._get_domain(url) else 0
        features['uses_https'] = 1 if url.startswith('https') else 0
        domain = self._get_domain(url)
        features['domain_length'] = len(domain)
        features['domain_has_ip'] = 1 if self._is_ip_address(domain) else 0
        features['has_suspicious_tld'] = 1 if self._is_suspicious_tld(domain) else 0
        parsed = urllib.parse.urlparse(url)
        features['path_length'] = len(parsed.path)
        features['has_query_params'] = 1 if parsed.query else 0
        features['url_entropy'] = self._calculate_entropy(url)
        features['has_random_string'] = 1 if self._has_random_string(domain) else 0
        features['num_digits'] = sum(c.isdigit() for c in url)
        features['has_brand_keywords'] = self._check_brand_keywords(url)
        features['has_login_keywords'] = self._check_login_keywords(url)
        features['is_shortened'] = 1 if self._is_url_shortener(url) else 0
        features['has_homoglyphs'] = 1 if self._detect_homoglyphs(domain) else 0
        return features

    def _get_domain(self, url: str) -> str:
        try: return urllib.parse.urlparse(url).netloc or url
        except: return url

    def _is_ip_address(self, domain: str) -> bool:
        return bool(re.match(r'^(\d{1,3}\.){3}\d{1,3}$', domain))

    def _is_suspicious_tld(self, domain: str) -> bool:
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work', '.click']
        return any(domain.endswith(tld) for tld in suspicious_tlds)

    def _calculate_entropy(self, text: str) -> float:
        if not text: return 0
        freq = {}
        for char in text: freq[char] = freq.get(char, 0) + 1
        length = len(text)
        return -sum((count/length) * np.log2(count/length) for count in freq.values())

    def _has_random_string(self, domain: str) -> bool:
        consonants = 'bcdfghjklmnpqrstvwxyz'
        count = sum(1 for c in domain.lower() if c in consonants)
        return count > len(domain) * 0.6 and len(domain) > 10

    def _check_brand_keywords(self, url: str) -> int:
        brands = ['paypal', 'amazon', 'apple', 'google', 'microsoft', 'facebook', 'netflix', 'bank', 'chase']
        return sum(1 for brand in brands if brand in url.lower())

    def _check_login_keywords(self, url: str) -> int:
        keywords = ['login', 'signin', 'account', 'verify', 'update', 'secure', 'password']
        return sum(1 for kw in keywords if kw in url.lower())

    def _is_url_shortener(self, url: str) -> bool:
        shorteners = ['bit.ly', 'tinyurl', 't.co', 'goo.gl', 'ow.ly', 'is.gd']
        return any(s in url for s in shorteners)

    def _detect_homoglyphs(self, domain: str) -> bool:
        homoglyphs = {'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'х': 'x', 'у': 'y'}
        return any(char in homoglyphs for char in domain)

    def get_feature_names(self) -> List[str]:
        sample_url = "https://www.example.com/login?user=test"
        return list(self.extract_features(sample_url).keys())

class URLDetector:
    def __init__(self, model_path: str = "models/url_model.pkl"):
        self.model = None
        self.feature_extractor = URLFeatureExtractor()
        self.model_path = model_path
        self.feature_names = self.feature_extractor.get_feature_names()

    def train(self, X: pd.DataFrame, y: np.ndarray) -> Dict:
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        self.model = xgb.XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1, scale_pos_weight=3, random_state=42)
        self.model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
        y_pred = self.model.predict(X_test)
        metrics = {'accuracy': accuracy_score(y_test, y_pred), 'precision': precision_score(y_test, y_pred), 'recall': recall_score(y_test, y_pred), 'f1_score': f1_score(y_test, y_pred)}
        logger.info(f"URL Detector trained - Metrics: {metrics}")
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.model, self.model_path)
        return metrics

    def predict(self, url: str) -> Dict:
        features = self.feature_extractor.extract_features(url)
        feature_vector = np.array([[features.get(name, 0) for name in self.feature_names]])
        if self.model is None:
            if os.path.exists(self.model_path): self.model = joblib.load(self.model_path)
            else: return {"error": "Model not trained", "is_phishing": False, "confidence": 0.5}
        prediction = self.model.predict(feature_vector)[0]
        probability = self.model.predict_proba(feature_vector)[0]
        return {"url": url, "is_phishing": bool(prediction), "confidence": float(max(probability)), "phishing_probability": float(probability[1]), "features": features, "model": "XGBoost URL Detector"}
