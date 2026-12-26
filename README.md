# 🛡️ PhishGuard AI — Adaptive Multi-Modal Phishing Detection System

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🎯 Overview
PhishGuard AI is a novel, multi-modal phishing detection system that combines URL analysis, NLP-based email inspection, visual similarity detection, and behavioral analysis into a single unified framework. It addresses critical research gaps in existing phishing detection literature.

## 🔬 Research Gaps Addressed
| Gap | Our Solution |
|-----|-------------|
| Single-modality detection | **Multi-modal fusion** (URL + Email + Visual + Behavioral) |
| Static models | **Adaptive online learning** for zero-day detection |
| Black-box decisions | **Explainable AI** (SHAP + LIME) |
| No visual checking | **Computer vision** for lookalike website detection |
| No real-time protection | **Browser extension** for live protection |
| No campaign tracking | **Temporal analysis** dashboard |
| English-only | **Multilingual NLP** support |

## 🚀 Quick Start
```bash
git clone https://github.com/alexverma180-gif/Phishing-guard-AI.git
cd PhishGuard-AI
pip install -r requirements.txt
chmod +x setup.sh
./setup.sh
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

## 🐳 Docker Deployment
```bash
docker-compose up --build
```
