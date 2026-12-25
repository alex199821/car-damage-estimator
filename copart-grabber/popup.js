const countEl = document.getElementById('count');

chrome.storage.local.get({ lots: {} }, (r) => {
  countEl.textContent = `Saved lots: ${Object.keys(r.lots).length}`;
});

document.getElementById('dl').onclick = () => {
  chrome.storage.local.get({ lots: {} }, (r) => {
    const blob = new Blob([JSON.stringify(Object.values(r.lots), null, 2)], { type: 'application/json' });
    chrome.downloads.download({ url: URL.createObjectURL(blob), filename: 'copart_lots.json' });
  });
};

document.getElementById('clr').onclick = () => {
  chrome.storage.local.set({ lots: {} }, () => {
    countEl.textContent = 'Saved lots: 0';
  });
};
