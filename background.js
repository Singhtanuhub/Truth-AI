chrome.runtime.onInstalled.addListener(() => {
    chrome.contextMenus.create({
        id: 'analyzeSelection',
        title: 'Analyze with Misinformation Detector',
        contexts: ['selection']
    });
});
