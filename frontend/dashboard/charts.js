// PhishGuard AI Dashboard - Chart Configurations
document.addEventListener('DOMContentLoaded', () => {
  initTimelineChart();
  initDistributionChart();
});

function initTimelineChart() {
  const ctx = document.getElementById('timelineChart');
  if (!ctx) return;
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
      datasets: [
        { label: 'Phishing Detected', data: [12, 19, 8, 15, 22, 10, 14], borderColor: '#ff4444', backgroundColor: 'rgba(255,68,68,0.1)', tension: 0.4, fill: true },
        { label: 'Legitimate', data: [150, 180, 200, 170, 190, 210, 195], borderColor: '#00ff88', backgroundColor: 'rgba(0,255,136,0.1)', tension: 0.4, fill: true }
      ]
    },
    options: {
      responsive: true,
      plugins: { legend: { labels: { color: '#ccd6f6' } } },
      scales: { x: { ticks: { color: '#8892b0' }, grid: { color: 'rgba(255,255,255,0.05)' } }, y: { ticks: { color: '#8892b0' }, grid: { color: 'rgba(255,255,255,0.05)' } } }
    }
  });
}

function initDistributionChart() {
  const ctx = document.getElementById('distributionChart');
  if (!ctx) return;
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['URL Phishing', 'Email Phishing', 'Visual Phishing', 'Legitimate'],
      datasets: [{ data: [35, 25, 15, 25], backgroundColor: ['#ff4444', '#FFA500', '#7b2ff7', '#00ff88'], borderWidth: 0 }]
    },
    options: { responsive: true, plugins: { legend: { position: 'bottom', labels: { color: '#ccd6f6', padding: 16 } } } }
  });
}
