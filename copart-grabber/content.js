(function () {
  if (performance.setResourceTimingBufferSize) {
    performance.setResourceTimingBufferSize(1000);
  }

  let lastSavedCount = -1;
  let saveTimeout = null;

  function collectImages() {
    const imgSet = new Set();

    const isCopartImg = (url) => {
      if (!url || typeof url !== 'string') return false;
      const lower = url.toLowerCase();
      return (
        (lower.includes('cs.copart.com') || lower.includes('ids-c-prod') || lower.includes('copartimages')) &&
        (lower.includes('_hrs') || lower.includes('_thb') || lower.includes('_ful'))
      );
    };

    const normalize = (url) =>
      url.replace('_thb.', '_hrs.').replace('_ful.', '_hrs.');

    performance.getEntriesByType('resource').forEach((r) => {
      if (isCopartImg(r.name)) imgSet.add(normalize(r.name));
    });

    document.querySelectorAll('img').forEach((img) => {
      [img.currentSrc, img.src, img.getAttribute('data-src'), img.getAttribute('ng-src')].forEach((u) => {
        if (isCopartImg(u)) imgSet.add(normalize(u));
      });
    });

    return [...imgSet].sort();
  }

  function saveLot(force = false) {
    const images = collectImages();
    if (!force && images.length <= lastSavedCount) return;

    const text = document.body.innerText || '';
    const grab = (label) => {
      const m = text.match(new RegExp(`${label}:?\\s*\\n?\\s*([^\\n]+)`, 'i'));
      return m ? m[1].trim() : null;
    };
    const hMatch = text.match(/Highlights:\s*([\s\S]*?)Additional information:/i);

    const lotIdMatch = window.location.pathname.match(/\/lot\/(\d+)/);
    const key = lotIdMatch ? lotIdMatch[1] : window.location.href;

    const lotData = {
      lot_id: lotIdMatch ? lotIdMatch[1] : null,
      url: window.location.href,
      scraped_at: new Date().toISOString(),
      lot_details: {
        category: grab('Category'),
        run_condition: grab('Run condition'),
        odometer: grab('Odometer'),
        has_key: grab('Has key'),
        vrn: grab('VRN'),
        v5_available: grab('V5 available'),
        primary_damage: grab('Primary damage'),
        estimated_retail_value: grab('Estimated retail value'),
        fuel: grab('Fuel'),
        body_style: grab('Body style'),
        colour: grab('Colour'),
        transmission: grab('Transmission'),
        drive: grab('Drive'),
        vat_to_be_added: grab('VAT to be added to final price'),
        highlights: hMatch ? hMatch[1].split('\n').map((s) => s.trim()).filter(Boolean) : [],
        additional_information: grab('Additional information'),
      },
      images_hrs: images,
    };

    lastSavedCount = images.length;
    chrome.storage.local.get({ lots: {} }, (res) => {
      res.lots[key] = lotData;
      chrome.storage.local.set({ lots: res.lots }, () => {
        console.log(`[Copart Grabber] Saved lot ${key} (${images.length} images)`);
      });
    });
  }

  function scheduleSave(force = false) {
    clearTimeout(saveTimeout);
    saveTimeout = setTimeout(() => saveLot(force), 2000);
  }

  // Wait 6s for Angular + gallery to load before the first save
  setTimeout(() => saveLot(true), 6000);

  // Keep re-saving whenever more images finish loading
  const observer = new MutationObserver(() => scheduleSave(false));
  observer.observe(document.documentElement, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ['src', 'data-src', 'ng-src'],
  });

  // Also re-check when you switch to a background tab
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) scheduleSave(false);
  });
})();
