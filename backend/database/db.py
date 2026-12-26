"""
Database setup and operations
"""
import sqlite3
import json
from datetime import datetime
from typing import Dict, List
from loguru import logger

DATABASE_PATH = "phishguard.db"

async def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS detections (id TEXT PRIMARY KEY, url TEXT, is_phishing INTEGER, confidence REAL, phishing_probability REAL, model_used TEXT, features_json TEXT, explanation_json TEXT, timestamp TEXT, user_feedback INTEGER, actual_label INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY AUTOINCREMENT, detection_id TEXT, actual_label INTEGER, comments TEXT, timestamp TEXT, FOREIGN KEY (detection_id) REFERENCES detections(id))''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS model_performance (id INTEGER PRIMARY KEY AUTOINCREMENT, model_name TEXT, accuracy REAL, precision REAL, recall REAL, f1_score REAL, timestamp TEXT, samples_count INTEGER)''')
    conn.commit()
    conn.close()
    logger.info("Database initialized")

async def close_db():
    logger.info("Database connections closed")

def save_detection(detection: Dict):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''INSERT OR REPLACE INTO detections (id, url, is_phishing, confidence, phishing_probability, model_used, features_json, explanation_json, timestamp, user_feedback, actual_label) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (detection.get('detection_id'), detection.get('url', ''), int(detection.get('is_phishing', False)), detection.get('confidence', 0.5), detection.get('phishing_probability', 0.5), detection.get('model', ''), json.dumps(detection.get('individual_results', {})), json.dumps(detection.get('explanation', {})), detection.get('timestamp', datetime.now().isoformat()), None, None))
    conn.commit()
    conn.close()

def save_feedback(detection_id: str, actual_label: bool, comments: str = None):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''INSERT INTO feedback (detection_id, actual_label, comments, timestamp) VALUES (?, ?, ?, ?)''', (detection_id, int(actual_label), comments, datetime.now().isoformat()))
    cursor.execute('''UPDATE detections SET user_feedback = 1, actual_label = ? WHERE id = ?''', (int(actual_label), detection_id))
    conn.commit()
    conn.close()

def get_detections(limit: int = 100, offset: int = 0) -> List[Dict]:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('''SELECT * FROM detections ORDER BY timestamp DESC LIMIT ? OFFSET ?''', (limit, offset))
    columns = [desc[0] for desc in cursor.description]
    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    return results

def get_stats() -> Dict:
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM detections')
    total = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM detections WHERE is_phishing = 1')
    phishing = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM detections WHERE user_feedback IS NOT NULL')
    with_feedback = cursor.fetchone()[0]
    conn.close()
    return {'total_detections': total, 'phishing_detected': phishing, 'legitimate_detected': total - phishing, 'with_feedback': with_feedback, 'phishing_rate': phishing / max(total, 1)}
