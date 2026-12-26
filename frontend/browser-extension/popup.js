// PhishGuard AI - Popup Script
const API_BASE_URL = 'http://localhost:8000/api/v1';
let isEnabled = true;

document.addEventListener('DOMContentLoaded', async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab && tab.url) {
    document.getElementById('currentUrl').textContent = tab.url;
    checkURL(tab.url);
  }
  loadStats();
  document.getElementById('checkBtn').addEventListener('click', async () => {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab && tab.url) checkURL(tab.url);
  });
  document.getElementById('toggleBtn').addEventListener('click', toggleExtension);
  document.getElementById('dashboardBtn').addEventListener('click', openDashboard);
});

async function checkURL(url) {
  const statusDot = document.getElementById('statusDot');
  const statusText = document.getElementById('statusText');
  const resultCard = document.getElementById('resultCard');
  statusDot.className = 'status-dot';
  statusText.textContent = 'Analyzing...';
  resultCard.style.display = 'none';
  try {
    const response = await fetch(`${API_BASE_URL}/detect/url`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url, include_explanation: true }) });
    const result = await response.json();
    displayResult(result);
  } catch (error) {
    statusDot.className = 'status-dot';
    statusText.textContent = 'Server Unreachable';
    document.getElementById('currentUrl').textContent = 'Make sure PhishGuard AI backend is running on port 8000';
  }
}

function displayResult(result) {
  const statusDot = document.getElementById('statusDot');
  const statusText = document.getElementById('statusText');
  const resultCard = document.getElementById('resultCard');
  const verdict = document.getElementById('verdict');
  const confidenceFill = document.getElementById('confidenceFill');
  const confidenceText = document.getElementById('confidenceText');
  const details = document.getElementById('details');
  resultCard.style.display = 'block';
  if (result.is_phishing) {
    statusDot.className = 'status-dot danger';
    statusText.textContent = '🚨 Phishing Detected!';
    verdict.className = 'verdict phishing';
    verdict.textContent = '🚨 PHISHING DETECTED';
    confidenceFill.style.width = `${result.confidence * 100}%`;
    confidenceFill.style.background = 'linear-gradient(90deg, #ff4444, #ff6b6b)';
  } else {
    statusDot.className = 'status-dot safe';
    statusText.textContent = '✅ Safe Website';
    verdict.className = 'verdict safe';
    verdict.textContent = '✅ LEGITIMATE';
    confidenceFill.style.width = `${result.confidence * 100}%`;
    confidenceFill.style.background = 'linear-gradient(90deg, #00ff88, #00cc6a)';
  }
  confidenceText.textContent = `Confidence: ${(result.confidence * 100).toFixed(1)}% | Risk: ${(result.phishing_probability * 100).toFixed(1)}%`;
  if (result.explanation && result.explanation.reasons) {
    let detailsHTML = '<ul>';
    result.explanation.reasons.forEach(reason => { detailsHTML += `<li>${reason}</li>`; });
    detailsHTML += '</ul>';
    details.innerHTML = detailsHTML;
  }
}

async function loadStats() {
  try {
    const response = await fetch(`${API_BASE_URL}/stats`);
    const stats = await response.json();
    document.getElementById('totalDetections').textContent = stats.total_detections || 0;
    document.getElementById('phishingBlocked').textContent = stats.phishing_detected || 0;
  } catch (error) {
    document.getElementById('totalDetections').textContent = '—';
    document.getElementById('phishingBlocked').textContent = '—';
  }
}

async function toggleExtension() {
  isEnabled = !isEnabled;
  const toggleBtn = document.getElementById('toggleBtn');
  chrome.runtime.sendMessage({ action: 'toggleExtension', enabled: isEnabled });
  toggleBtn.textContent = isEnabled ? '⏸️ Pause Protection' : '▶️ Enable Protection';
}

function openDashboard() {
  chrome.tabs.create({ url: 'http://localhost:8000/dashboard' });
}
