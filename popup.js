const API_URL = 'http://localhost:8000/api/v1';

const scanPageBtn = document.getElementById('scanPageBtn');
const scanSelectionBtn = document.getElementById('scanSelectionBtn');
const resultsDiv = document.getElementById('results');
const resultsContent = document.getElementById('resultsContent');
const statusMsg = document.getElementById('statusMsg');

function setStatus(msg, isError = false) {
    statusMsg.innerHTML = msg;
    statusMsg.style.color = isError ? '#dc2626' : '#333';
}

async function getPageText() {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const results = await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: () => document.body.innerText.substring(0, 3000)
    });
    return results[0]?.result || '';
}

async function getSelectedText() {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const results = await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: () => window.getSelection().toString()
    });
    return results[0]?.result || '';
}

function displayResults(data) {
    const credibility = data.credibility_score || 50;
    const isFake = data.is_fake || false;
    const isScam = data.is_scam || false;
    
    let scoreClass = credibility >= 70 ? 'score-high' : (credibility >= 40 ? 'score-medium' : 'score-low');
    let scoreIcon = credibility >= 70 ? '✅' : (credibility >= 40 ? '⚠️' : '🚨');
    let alertClass = isScam ? 'alert-scam' : (isFake ? 'alert-fake' : 'alert-real');
    let alertText = isScam ? '🚨 SCAM ALERT!' : (isFake ? '⚠️ MISINFORMATION!' : '✅ Legitimate');
    
    resultsContent.innerHTML = `
        <div class="score ${scoreClass}">${scoreIcon} Credibility: ${credibility}/100</div>
        <div class="alert ${alertClass}">${alertText}</div>
        <div style="margin-top:10px"><strong>Explanation:</strong><br>${data.explanation?.summary || 'Analysis completed'}</div>
    `;
    resultsDiv.style.display = 'block';
}

async function scanPage() {
    setStatus('🔍 Analyzing...');
    resultsDiv.style.display = 'none';
    const text = await getPageText();
    if (!text || text.length < 50) { setStatus('❌ Not enough text', true); return; }
    try {
        const res = await fetch(`${API_URL}/analyze/text`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text.substring(0, 3000), source: 'Extension' })
        });
        if (res.ok) displayResults(await res.json());
        else setStatus('❌ Backend error', true);
    } catch(e) { setStatus(`❌ ${e.message}`, true); }
    setStatus('✅ Done');
}

async function scanSelection() {
    setStatus('🔍 Analyzing...');
    resultsDiv.style.display = 'none';
    const text = await getSelectedText();
    if (!text || text.length < 10) { setStatus('❌ No text selected', true); return; }
    try {
        const res = await fetch(`${API_URL}/analyze/text`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text, source: 'Extension' })
        });
        if (res.ok) displayResults(await res.json());
        else setStatus('❌ Backend error', true);
    } catch(e) { setStatus(`❌ ${e.message}`, true); }
    setStatus('✅ Done');
}

scanPageBtn.onclick = scanPage;
scanSelectionBtn.onclick = scanSelection;
