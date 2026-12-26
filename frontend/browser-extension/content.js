// PhishGuard AI - Content Script
(function() {
  'use strict';
  let currentResult = null;
  let warningBanner = null;

  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.action === 'phishingResult') {
      currentResult = message.data;
      handleDetectionResult(message.data);
    }
  });

  function handleDetectionResult(result) {
    removeWarningBanner();
    if (result.is_phishing) showPhishingWarning(result);
    else if (result.phishing_probability > 0.4) showSuspiciousWarning(result);
  }

  function showPhishingWarning(result) {
    warningBanner = document.createElement('div');
    warningBanner.id = 'phishguard-warning';
    warningBanner.innerHTML = `
      <div style="position: fixed; top: 0; left: 0; right: 0; z-index: 2147483647; background: linear-gradient(135deg, #ff4444, #cc0000); color: white; padding: 15px 20px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; font-size: 14px; box-shadow: 0 4px 20px rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: space-between; animation: slideDown 0.3s ease-out;">
        <div style="display: flex; align-items: center; gap: 12px;">
          <span style="font-size: 24px;">🚨</span>
          <div>
            <strong style="font-size: 16px;">PhishGuard AI Alert: Phishing Website Detected!</strong>
            <div style="font-size: 12px; margin-top: 4px; opacity: 0.9;">Confidence: ${(result.confidence * 100).toFixed(1)}% | This site may be trying to steal your information.</div>
          </div>
        </div>
        <div style="display: flex; gap: 8px;">
          <button id="pg-report-fp" style="background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.4); color: white; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-size: 12px;">Report False Positive</button>
          <button id="pg-leave" style="background: white; color: #cc0000; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-weight: bold; font-size: 12px;">Leave Site</button>
        </div>
      </div>
      <style>@keyframes slideDown { from { transform: translateY(-100%); } to { transform: translateY(0); } }</style>
    `;
    document.body.insertBefore(warningBanner, document.body.firstChild);
    document.getElementById('pg-leave').addEventListener('click', () => { window.history.back(); });
    document.getElementById('pg-report-fp').addEventListener('click', () => {
      chrome.runtime.sendMessage({ action: 'submitFeedback', data: { detection_id: result.detection_id, actual_label: false, comments: 'User reported as false positive' } });
      removeWarningBanner();
      alert('Thank you for your feedback!');
    });
    blockForms();
  }

  function showSuspiciousWarning(result) {
    warningBanner = document.createElement('div');
    warningBanner.id = 'phishguard-warning';
    warningBanner.innerHTML = `
      <div style="position: fixed; top: 0; left: 0; right: 0; z-index: 2147483647; background: linear-gradient(135deg, #FFA500, #FF8C00); color: white; padding: 12px 20px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; font-size: 14px; box-shadow: 0 4px 20px rgba(0,0,0,0.3); display: flex; align-items: center; justify-content: space-between;">
        <div style="display: flex; align-items: center; gap: 12px;">
          <span style="font-size: 20px;">⚠️</span>
          <div>
            <strong>PhishGuard AI: This site looks suspicious</strong>
            <div style="font-size: 12px; margin-top: 2px; opacity: 0.9;">Risk: ${(result.phishing_probability * 100).toFixed(1)}% - Proceed with caution</div>
          </div>
        </div>
        <button id="pg-dismiss" style="background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.4); color: white; padding: 4px 10px; border-radius: 4px; cursor: pointer; font-size: 12px;">Dismiss</button>
      </div>
    `;
    document.body.insertBefore(warningBanner, document.body.firstChild);
    document.getElementById('pg-dismiss').addEventListener('click', removeWarningBanner);
  }

  function removeWarningBanner() {
    if (warningBanner) { warningBanner.remove(); warningBanner = null; }
  }

  function blockForms() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
      const warning = document.createElement('div');
      warning.style.cssText = 'background: #fff3cd; border: 2px solid #ffc107; color: #856404; padding: 10px; margin-bottom: 10px; border-radius: 4px; font-family: sans-serif; font-size: 13px;';
      warning.innerHTML = '⚠️ <strong>PhishGuard AI Warning:</strong> This page has been flagged as potentially phishing. Do not enter sensitive information.';
      form.insertBefore(warning, form.firstChild);
      form.addEventListener('submit', (e) => {
        if (!confirm('PhishGuard AI has flagged this page as phishing. Are you sure you want to submit this form?')) e.preventDefault();
      });
    });
    const passwordFields = document.querySelectorAll('input[type="password"]');
    passwordFields.forEach(field => {
      field.style.border = '3px solid #ff4444';
      field.title = 'PhishGuard AI Warning: Do not enter passwords on suspicious sites!';
    });
  }

  chrome.runtime.sendMessage({ action: 'checkURL', url: window.location.href });
})();
