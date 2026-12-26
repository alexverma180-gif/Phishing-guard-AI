"""
Email-based Phishing Detector using NLP
"""
import re
import numpy as np
from typing import Dict, List
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
from loguru import logger

class EmailFeatureExtractor:
    def extract_features(self, email_content: Dict) -> Dict:
        features = {}
        subject = email_content.get('subject', '')
        body = email_content.get('body', '')
        sender = email_content.get('sender', '')
        full_text = f"{subject} {body}"
        features['subject_length'] = len(subject)
        features['body_length'] = len(body)
        features['num_words'] = len(full_text.split())
        urgency_words = ['urgent', 'immediately', 'asap', 'expire', 'act now', 'warning', 'alert']
        features['urgency_score'] = sum(1 for word in urgency_words if word in full_text.lower())
        threat_words = ['password', 'account', 'verify', 'confirm', 'suspended', 'locked', 'click here']
        features['threat_score'] = sum(1 for word in threat_words if word in full_text.lower())
        urls = re.findall(r'https?://\S+', full_text)
        features['num_urls'] = len(urls)
        features['has_shortened_urls'] = sum(1 for url in urls if any(s in url for s in ['bit.ly', 'tinyurl', 't.co']))
        features['has_attachment'] = 1 if email_content.get('has_attachment', False) else 0
        features['sender_domain_mismatch'] = 0 # Simplified
        features['is_free_email'] = 1 if any(d in sender.lower() for d in ['gmail.com', 'yahoo.com', 'hotmail.com']) else 0
        features['has_typos'] = sum(1 for typo in ['teh', 'adn', 'recieve'] if typo in full_text.lower())
        brands = ['paypal', 'amazon', 'apple', 'google', 'microsoft', 'bank', 'irs']
        features['brand_mentions'] = sum(1 for brand in brands if brand in full_text.lower())
        features['has_html'] = 1 if '<html' in body.lower() else 0
        features['has_forms'] = 1 if '<form' in body.lower() else 0
        return features

    def get_feature_names(self) -> List[str]:
        sample = {'subject': 'Test', 'body': 'Test body', 'sender': 'test@example.com', 'has_attachment': False}
        return list(self.extract_features(sample).keys())

class EmailDetector:
    def __init__(self, model_path: str = "models/email_model.pkl", tfidf_path: str = "models/email_tfidf.pkl"):
        self.model = None
        self.tfidf = None
        self.feature_extractor = EmailFeatureExtractor()
        self.model_path = model_path
        self.tfidf_path = tfidf_path
        self.feature_names = self.feature_extractor.get_feature_names()

    def train(self, emails: List[Dict], labels: np.ndarray) -> Dict:
        feature_vectors = []
        texts = []
        for email in emails:
            features = self.feature_extractor.extract_features(email)
            feature_vectors.append([features.get(name, 0) for name in self.feature_names])
            texts.append(f"{email.get('subject', '')} {email.get('body', '')}")
        X_structured = np.array(feature_vectors)
        self.tfidf = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words='english')
        X_tfidf = self.tfidf.fit_transform(texts).toarray()
        X = np.hstack([X_structured, X_tfidf])
        X_train, X_test, y_train, y_test = train_test_split(X, labels, test_size=0.2, random_state=42, stratify=labels)
        self.model = RandomForestClassifier(n_estimators=200, max_depth=15, class_weight='balanced', random_state=42, n_jobs=-1)
        self.model.fit(X_train, y_train)
        y_pred = self.model.predict(X_test)
        metrics = {'accuracy': accuracy_score(y_test, y_pred), 'precision': precision_score(y_test, y_pred), 'recall': recall_score(y_test, y_pred), 'f1_score': f1_score(y_test, y_pred)}
        logger.info(f"Email Detector trained - Metrics: {metrics}")
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.model, self.model_path)
        joblib.dump(self.tfidf, self.tfidf_path)
        return metrics

    def predict(self, email_content: Dict) -> Dict:
        features = self.feature_extractor.extract_features(email_content)
        feature_vector = np.array([[features.get(name, 0) for name in self.feature_names]])
        text = f"{email_content.get('subject', '')} {email_content.get('body', '')}"
        if self.model is None and os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            self.tfidf = joblib.load(self.tfidf_path)
        if self.model is None:
            return {"error": "Model not trained", "is_phishing": False, "confidence": 0.5}
        X_tfidf = self.tfidf.transform([text]).toarray()
        X_combined = np.hstack([feature_vector, X_tfidf])
        prediction = self.model.predict(X_combined)[0]
        probability = self.model.predict_proba(X_combined)[0]
        return {"is_phishing": bool(prediction), "confidence": float(max(probability)), "phishing_probability": float(probability[1]), "features": features, "model": "Email Detector (RF + TF-IDF)"}
