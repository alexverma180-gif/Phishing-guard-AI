#!/bin/bash

echo "🛡️ PhishGuard AI - Setup Script"
echo "================================="

echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "📁 Creating directories..."
mkdir -p backend/models
mkdir -p datasets
mkdir -p logs

echo "📊 Setting up sample datasets..."
python3 -c "
import pandas as pd
import numpy as np

np.random.seed(42)
n_samples = 1000

urls = []
labels = []

for i in range(n_samples):
    if i < n_samples // 2:
        domain = np.random.choice(['google.com', 'amazon.com', 'github.com', 'stackoverflow.com', 'wikipedia.org'])
        url = f'https://www.{domain}/page{i}'
        labels.append(0)
    else:
        suspicious_tlds = ['.tk', '.ml', '.xyz', '.top']
        tld = np.random.choice(suspicious_tlds)
        random_str = ''.join(np.random.choice(list('abcdefghijklmnopqrstuvwxyz0123456789'), size=8))
        url = f'http://{random_str}{tld}/login?verify=account&session={np.random.randint(10000,99999)}'
        labels.append(1)
    urls.append(url)

df = pd.DataFrame({'url': urls, 'label': labels})
df.to_csv('datasets/url_dataset.csv', index=False)
print(f'Created URL dataset with {len(df)} samples')
"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Start the backend: cd backend && uvicorn app:app --reload"
echo "3. Open dashboard: Open frontend/dashboard/index.html in browser"
echo "4. Install browser extension: chrome://extensions → Load unpacked → frontend/browser-extension"
echo ""
echo "🚀 Happy detecting!"
