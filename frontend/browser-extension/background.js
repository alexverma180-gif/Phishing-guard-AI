// PhishGuard AI - Background Service Worker
const API_BASE_URL = 'http://localhost:8000/api/v1';
let isExtensionEnabled = true;
let detectionCache = new Map();

chrome.runtime.onInstalled.addListener(() => {
  console.log('PhishGuard AI Extension installed');
  chrome.storage.sync.get(['enabled', 'apiUrl'], (result) => {
    isExtensionEnabled = result.enabled !== false;
    if (result.apiUrl) API_BASE_URL = result.apiUrl;
  });
});

chrome.webNavigation.onCompleted.addListener(async (details) => {
  if (!isExtensionEnabled) return;
  if (details.frameId !== 0) return;
  const url = details.url;
  if (url.startsWith('chrome://') || url.startsWith('about:')) return;
  if (detectionCache.has(url)) {
    const cached = detectionCache.get(url);
    if (Date.now() - cached.timestamp < 300000) {
      sendResultToTab(details.tabId, cached.result);
      return;
    }
  }
  await checkURL(url, details.tabId);
}, { url: [{ schemes: ['http', 'https'] }] });

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === 'checkURL') {
    checkURL(message.url, sender.tab?.id).then(sendResponse);
    return true;
  }
  if (message.action === 'toggleExtension') {
    isExtensionEnabled = message.enabled;
    chrome.storage.sync.set({ enabled: isExtensionEnabled });
    sendResponse({ status: 'ok', enabled: isExtensionEnabled });
  }
  if (message.action === 'getStats') {
    getStats().then(sendResponse);
    return true;
  }
  if (message.action === 'submitFeedback') {
    submitFeedback(message.data).then(sendResponse);
    return true;
  }
});

async function checkURL(url, tabId) {
  try {
    const response = await fetch(`${API_BASE_URL}/detect/url`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: url, include_explanation: true })
    });
    if (!response.ok) throw new Error('API request failed');
    const result = await response.json();
    detectionCache.set(url, { result: result, timestamp: Date.now() });
    if (tabId) sendResultToTab(tabId, result);
    updateBadge(result);
    return result;
  } catch (error) {
    console.error('PhishGuard AI Error:', error);
    const errorResult = { is_phishing: false, confidence: 0.5, phishing_probability: 0.5, error: error.message, explanation: { verdict: 'UNKNOWN', reasons: ['Could not connect to PhishGuard AI server.'] } };
    if (tabId) sendResultToTab(tabId, errorResult);
    return errorResult;
  }
}

function sendResultToTab(tabId, result) {
  chrome.tabs.sendMessage(tabId, { action: 'phishingResult', data: result }).catch(() => {});
}

function updateBadge(result) {
  if (result.is_phishing) {
    chrome.action.setBadgeText({ text: '!' });
    chrome.action.setBadgeBackgroundColor({ color: '#FF0000' });
  } else if (result.phishing_probability > 0.4) {
    chrome.action.setBadgeText({ text: '?' });
    chrome.action.setBadgeBackgroundColor({ color: '#FFA500' });
  } else {
    chrome.action.setBadgeText({ text: '✓' });
    chrome.action.setBadgeBackgroundColor({ color: '#00AA00' });
  }
}

async function getStats() {
  try {
    const response = await fetch(`${API_BASE_URL}/stats`);
    return await response.json();
  } catch (error) { return { error: error.message }; }
}

async function submitFeedback(data) {
  try {
    const response = await fetch(`${API_BASE_URL}/feedback`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    return await response.json();
  } catch (error) { return { error: error.message }; }
}

setInterval(() => {
  const now = Date.now();
  for (const [url, data] of detectionCache) {
    if (now - data.timestamp > 600000) detectionCache.delete(url);
  }
}, 60000);
