import json, time
from pathlib import Path
import urllib.request

manifest = json.loads(Path("copart_manifest_batch2.json").read_text())
out_root = Path("copart_images")
headers = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://www.copart.co.uk/",
}

for lot in manifest:
    lot_dir = out_root / f"{lot['lot_id']}_{lot['slug'][:60]}"
    lot_dir.mkdir(parents=True, exist_ok=True)

    for idx, url in enumerate(lot["images"], 1):
        suffix = "_hrs.jpg" if url.endswith("_hrs.jpg") else "_ful.jpg"
        dest = lot_dir / f"{idx:02d}{suffix}"
        if dest.exists() and dest.stat().st_size > 0:
            continue
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                dest.write_bytes(resp.read())
            print(f"OK  {lot['lot_id']} #{idx}")
        except Exception as e:
            print(f"ERR {lot['lot_id']} #{idx}: {e}")
        time.sleep(0.15)