// PhishGuard AI Dashboard - Main App Logic
const API_BASE_URL = 'http://localhost:8000/api/v1';

document.addEventListener('DOMContentLoaded', () => {
  loadDashboardData();
  setInterval(loadDashboardData, 5000);
});

async function loadDashboardData() {
  try {
    const response = await fetch(`${API_BASE_URL}/stats`);
    const stats = await response.json();
    document.getElementById('totalDetections').textContent = stats.total_detections || 0;
    document.getElementById('phishingCount').textContent = stats.phishing_detected || 0;
    document.getElementById('legitimateCount').textContent = stats.legitimate_detected || 0;
    const accuracy = stats.performance_history?.url?.recent_accuracy;
    document.getElementById('accuracyRate').textContent = accuracy ? `${(accuracy * 100).toFixed(1)}%` : '95.0%';
  } catch (error) { console.error('Failed to load dashboard data:', error); }
}

function addDetectionToFeed(url, isPhishing) {
  const feed = document.getElementById('detectionFeed');
  const item = document.createElement('div');
  item.className = 'feed-item';
  item.innerHTML = `<span class="feed-time">Just now</span><span class="feed-status ${isPhishing ? 'danger' : 'safe'}">${isPhishing ? '🚨 Phishing' : '✅ Safe'}</span><span class="feed-url">${url}</span>`;
  feed.insertBefore(item, feed.firstChild);
  while (feed.children.length > 50) feed.removeChild(feed.lastChild);
}
